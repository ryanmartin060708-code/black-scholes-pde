"""Render static figures from saved experiments and a fresh reference solve."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from experiments.common import ROOT, P
from src.models.black_scholes import analytical, payoff
from src.solvers.pde_solver import BlackScholesPDESolver
from src.monte_carlo.simulator import MonteCarloPricer

BLUE, RED, GREEN = "#154a79", "#cb572c", "#008176"


def read(name):
    return pd.read_csv(ROOT / "data" / (name + ".csv"))


def panel(title, x, y, projection=None):
    fig = plt.figure(figsize=(7.6,4.5), layout="constrained")
    ax = fig.add_subplot(projection=projection)
    ax.set_title(title, loc="left", pad=14, fontweight="bold", color="#172e45")
    ax.set(xlabel=x,ylabel=y)
    return ax


def finish(ax, name):
    if ax.get_legend_handles_labels()[1]:
        ax.legend(frameon=False)
    ax.figure.savefig(ROOT / "plots" / (name + ".png"),dpi=155)
    plt.close(ax.figure)


def render():
    (ROOT / "plots").mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({"axes.spines.top":False,"axes.spines.right":False,
                         "axes.grid":True,"grid.alpha":.2,"axes.axisbelow":True,
                         "axes.prop_cycle":plt.cycler(color=[BLUE,RED,GREEN])})
    sol = BlackScholesPDESolver(P).solve(store_history=True)
    s = sol.grid.centers[:200]
    exact = analytical(P,spot=s)
    for name,title,fn in [("payoff_diagram","Payoff at expiry",lambda k:payoff(s,100,k)),
                          ("analytical","One year until expiry",lambda k:analytical(P,k,s))]:
        ax = panel(title,"Asset price","Option value")
        for k in ("call","put"):
            ax.plot(s,fn(k),label=k.title())
        finish(ax,name)
    ax = panel("Call prices across the grid","Asset price","Call value")
    ax.plot(s,exact,label="Analytical")
    ax.scatter(s[::8],sol.values[:200:8],facecolors="none",edgecolors=RED,label="Finite volume")
    finish(ax,"price_comparison")
    ax = panel("Cell-center error after 500 steps","Asset price","Absolute error")
    ax.plot(s,abs(sol.values[:200]-exact))
    finish(ax,"absolute_error")
    ax = panel("Uniform grid near the strike","Asset price","Years until expiry")
    ax.scatter(*np.meshgrid(np.arange(95.5,105),np.arange(6)*.002),s=14)
    ax.axvline(100,color=RED,label="Strike")
    finish(ax,"grid")
    ax = panel("Each interior face carries one shared flux","Asset price","")
    for i in range(3):
        ax.axvspan(99+i,100+i,color=BLUE,alpha=.18 if i==1 else .05)
        ax.scatter(99.5+i,.5,color=BLUE)
        ax.text(99.5+i,.4,["i − 1","i","i + 1"][i],ha="center")
    for x in (100,101):
        ax.annotate("",(x+.22,.7),(x-.22,.7),arrowprops=dict(arrowstyle="->",color=RED))
        ax.text(x,.76,f"F({x})",ha="center")
    ax.set(ylim=(0,1),yticks=[],xticks=[99,100,101,102])
    finish(ax,"control_volumes")
    t = sol.grid.times
    ax = panel("Call value from expiry to one year","Asset price","Years until expiry","3d")
    ax.plot_surface(*np.meshgrid(s,t),sol.history[:,:200],cmap="viridis")
    ax.set_zlabel("Value")
    finish(ax,"pde_surface")
    ax = panel("Call value near the strike","Asset price","Years until expiry")
    mesh = ax.pcolormesh(s[50:150],t,sol.history[:,50:150],shading="auto",cmap="viridis")
    ax.figure.colorbar(mesh,label="Call value")
    finish(ax,"heatmap")
    mc = MonteCarloPricer(P)
    ax = panel("Risk-neutral sample paths","Elapsed years","Asset price")
    ax.plot(np.linspace(0,1,253),mc.paths(12).T,lw=.85,alpha=.75)
    finish(ax,"paths")
    ax = panel("Terminal asset prices across 100,000 draws","Asset price","Density")
    ax.hist(mc.terminal(np.random.default_rng(42).normal(size=100000)),bins=80,density=True)
    finish(ax,"terminal")
    ax = panel("Spatial refinement after time extrapolation","Cell width","Absolute call error")
    for k,d in read("grid_convergence").groupby("scheme"):
        ax.loglog(d.h,d.error,"o-",label=k.title())
    finish(ax,"grid_convergence")
    d = read("time_convergence")
    ax = panel("Backward Euler time refinement","Step size in years","Price difference")
    ax.loglog(d.dt,d.difference,"o-",label="Successive refinements")
    ax.loglog(d.dt,d.error,"s--",label="Against formula")
    finish(ax,"time_convergence")
    m = read("monte_carlo_convergence")
    ax = panel("Sampling uncertainty over 30 seeds","Simulated paths","Mean standard error")
    for paired,d in m.groupby("paired"):
        ax.loglog(d.groupby("paths").se.mean(),"o-",label="Antithetic" if paired else "Plain")
    finish(ax,"monte_carlo_convergence")
    d = m[m.paired & (m.paths==100000)]
    ax = panel("95% intervals for 100,000 antithetic paths","Random seed","Call value")
    ax.errorbar(d.seed,d.price,yerr=d.high-d.price,fmt=".",capsize=2)
    ax.axhline(analytical(P),color=RED,label="Analytical")
    finish(ax,"confidence")
    for name,key,label in [("strike_analysis","K","Strike"),("volatility_analysis","sigma","Annual volatility")]:
        for error in (False,True):
            ax = panel("PDE error by "+label.lower() if error else "Option prices by "+label.lower(),
                       label,"Absolute error" if error else "Option value")
            for kind,d in read(name).groupby("kind"):
                if error:
                    ax.semilogy(d[key],d.pde_error,"o-",label=kind.title())
                else:
                    line, = ax.plot(d[key],d.analytical,label=kind.title()+" formula")
                    ax.scatter(d[key],d.pde,edgecolors=line.get_color(),facecolors="none",label=kind.title()+" PDE")
                    ax.scatter(d[key],d.mc,color=line.get_color(),marker="x",label=kind.title()+" MC")
            finish(ax,name+("_error" if error else ""))
    ax = panel("Upper boundary sensitivity at fixed cell width","Upper boundary","Absolute call error")
    for v,d in read("domain_truncation").groupby("sigma"):
        ax.semilogy(d.s_max,d.pde_error,"o-",label=f"Volatility {v:.0%}")
    finish(ax,"domain_truncation")
    d = read("runtime_analysis")
    ax = panel("Median time for one call price","Method","Seconds (log scale)")
    times = [d.loc[d.method=="formula","seconds"].item(),
             d.loc[(d.cells==400) & (d.steps==500),"seconds"].item(),
             d.loc[d.paths==100000,"seconds"].item()]
    ax.bar(["Formula","400 × 500 PDE","100,000 MC"],
           times,color=[BLUE,RED,GREEN],log=True)
    finish(ax,"runtime")
    ax = panel("Accuracy and runtime for one fixed seed","Median seconds","Absolute call error")
    for k in ("PDE","MC"):
        a = d[d.method==k]
        ax.loglog(a.seconds,a.error,"o",label=k)
    finish(ax,"efficiency")


if __name__ == "__main__":
    render()

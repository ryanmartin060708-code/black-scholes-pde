"""Input controls, chart panels and downloadable results."""
from dataclasses import replace
import numpy as np
import pandas as pd
import streamlit as st

from src.models.black_scholes import BlackScholesParams, analytical
from . import charts as c
from .calculations import Scenario, sampling, sensitivities, validation
from .styles import MINT, BLUE, GOLD


def sync(source, target):
    st.session_state[target] = st.session_state[source]


def linked_price(label, key):
    slider = key + "_slider"
    st.session_state.setdefault(key, 100.)
    st.session_state.setdefault(slider, 100.)
    value = st.number_input(label, 1., 500., step=1., key=key,
                            on_change=sync, args=(key, slider))
    st.slider(label + " slider", 1., 500., step=.01, key=slider,
              label_visibility="collapsed", on_change=sync, args=(slider, key))
    return value


def controls():
    with st.sidebar:
        st.markdown('<div class="eyebrow">CONTRACT</div>', unsafe_allow_html=True)
        kind = st.radio("Option type", ["Call", "Put"], horizontal=True)
        spot = linked_price("Asset price", "spot")
        strike = linked_price("Strike price", "strike")
        sigma = st.slider("Annual volatility (%)", 1., 100., 20., .5)
        rate = st.slider("Risk-free rate (%)", -5., 20., 5., .25)
        years = st.slider("Years to expiration", .05, 5., 1., .05)
        with st.expander("Solver & simulation"):
            cells = st.number_input("Price cells", 40, 1600, 400, 20)
            steps = st.number_input("Time steps", 20, 2000, 500, 20)
            scheme = st.selectbox("Drift scheme", ["central", "upwind"])
            cutoff = None
            if st.checkbox("Set upper price limit"):
                cutoff = st.number_input("Upper price limit", 1., 10000., 400.)
            paths = st.selectbox("Simulated paths", [1000, 10000, 50000, 200000, 1000000],
                                 index=3, format_func=lambda n: f"{n:,}")
            seed = st.number_input("Random seed", 0, 2**32-1, 42)
            paired = st.checkbox("Antithetic pairs", True)
        st.caption("European exercise · No dividends · Constant rates")
    p = BlackScholesParams(spot, strike, rate/100, sigma/100, years)
    return Scenario(p, kind.lower(), cells, steps, scheme, cutoff, paths, seed, paired)


def show(fig, alt):
    st.plotly_chart(fig, theme=None, alt=alt, config={"displaylogo": False, "responsive": True})


def export(df, name):
    st.download_button("Download " + name.replace("_", " ") + " CSV",
                       df.to_csv(index=False).encode(), name+".csv", "text/csv",
                       on_click="ignore")


def pricing(s, sol, curve, mc, row):
    with st.container(border=True):
        st.subheader("Option value by asset price")
        show(c.pricing(curve, s, sol, mc), "PDE, formula and expiry payoff with Monte Carlo estimate at spot")
        st.caption(f"Spot {s.p.S0:,.2f}  ·  Strike {s.p.K:,.2f}  ·  "
                   f"{s.cells:,} cells × {s.steps:,} time steps  ·  {s.paths:,} simulated paths")
    a, b, d = st.columns(3)
    a.metric("Absolute PDE error", f"{row['absolute_error']:.6g}")
    pct = row["percent_error"]
    b.metric("Relative PDE error", "N/A" if pct is None else f"{pct:.4g}%")
    d.metric("PDE solve time", f"{row['pde_ms']:.1f} ms", help="Original solve time, excluding rendering.")
    st.caption("Errors compare the solver with the formula. Double-click a plot to restore its axes.")
    a, b = st.columns(2)
    with a:
        export(pd.DataFrame([row]), s.kind + "_price_summary")
    with b:
        export(curve, "price_curve")


def pde(s, sol, curve):
    st.subheader("Value across price and time")
    mode = st.radio("View", ["3D surface", "Heatmap"], horizontal=True)
    show(c.grid_plot(sol, mode == "3D surface"), mode+" of PDE prices")
    st.caption("Zero years left is the payoff at expiry. The plot samples the full grid for speed.")
    i = st.slider("Time step from expiry", 0, s.steps, s.steps)
    tau = sol.grid.times[i]
    x = sol.grid.centers
    truth = analytical(replace(s.p, T=tau), s.kind, x)
    fig = c.chart("Asset price", "Option value")
    c.line(fig, x, sol.history[i], f"PDE · {tau:.3f} years left")
    c.line(fig, x, curve.payoff, "Expiry payoff", BLUE, "dot")
    show(fig, "PDE value at selected time step")
    fig = c.chart("Asset price", "Absolute error", 250)
    err = abs(sol.history[i]-truth)
    c.line(fig, x, err, "Error", GOLD)
    show(fig, "Absolute error against the formula at each cell center")
    export(pd.DataFrame(dict(spot=x, years_left=tau, pde=sol.history[i],
                             formula=truth, absolute_error=err)), "time_slice")


def monte_carlo(s, exact):
    sim = s.simulator()
    st.subheader("Simulated asset prices")
    a, b = st.columns(2)
    with a:
        fig = c.chart("Elapsed years", "Asset price")
        for i, path in enumerate(sim.paths(18, 120)):
            c.line(fig, np.linspace(0, s.p.T, len(path)), path, str(i+1),
                   [MINT, BLUE, GOLD][i % 3], showlegend=False, opacity=.62)
        fig.update_layout(hovermode="closest")
        show(fig, "18 example geometric Brownian motion paths")
    with b:
        z = np.random.default_rng(s.seed).normal(size=min(s.paths, 50000))
        fig = c.chart("Asset price at expiration", "Draws")
        fig.add_histogram(x=sim.terminal(z), nbinsx=60, marker_color=BLUE)
        fig.add_vline(x=s.p.K, line_color=GOLD, annotation_text="Strike")
        show(fig, "Histogram of independent terminal prices")
    st.caption(f"18 example paths · Histogram of {len(z):,} independent terminal draws")
    d = sampling(s)
    st.subheader("Monte Carlo convergence")
    show(c.interval(d[d.paired == s.paired], exact), "Estimate and approximate 95% confidence interval")
    fig = c.chart("Simulated paths", "Standard error")
    fig.update_xaxes(type="log")
    for paired, name, color in [(False, "Independent", BLUE), (True, "Antithetic", MINT)]:
        group = d[d.paired == paired]
        c.line(fig, group.paths, group.se, name, color, dots=True)
    show(fig, "Sampling uncertainty at equal path counts")
    st.caption("Antithetic sampling pairs each shock with its opposite. Each pair counts as one independent observation.")
    export(d, "simulation")


def sensitivity(s, exact):
    st.subheader("Change one input at a time")
    st.caption("These curves use the Black–Scholes formula. The dot marks the current contract.")
    data = sensitivities(s)
    for fields in [(("sigma", "Volatility (%)"), ("K", "Strike price")),
                   (("T", "Years to expiration"), ("r", "Risk-free rate (%)"))]:
        for col, (key, label) in zip(st.columns(2), fields):
            with col:
                d = data[data.parameter == key]
                scale = 100 if key in ("r", "sigma") else 1
                fig = c.chart(label, "Price", 270)
                c.line(fig, d.value*scale, d.price, label, showlegend=False)
                c.marker(fig, getattr(s.p, key)*scale, exact)
                show(fig, "Formula price versus "+label)
    export(data, "sensitivity")


@st.cache_data(max_entries=8, show_spinner="Running refinement studies…")
def study(s):
    return validation(s)


def validate(s):
    st.subheader("Grid and time convergence")
    st.caption("Each study changes one count and keeps other settings fixed. Opposing errors can cancel, so the total error may rise.")
    if st.button("Measure again"):
        study.clear(s)
    d = study(s)
    for col, name, label in zip(st.columns(2), ["Space", "Time"], ["Price cells", "Time steps"]):
        with col:
            part = d[d.study == name]
            fig = c.chart(label, "Absolute price error", 270)
            c.line(fig, part["count"], part.error, name, dots=True, showlegend=False)
            show(fig, label+" versus error")
    st.subheader("Accuracy and runtime")
    fig = c.chart("Milliseconds · log scale", "Absolute price error")
    fig.update_xaxes(type="log")
    fig.update_layout(hovermode="closest")
    for k, color in zip(["Space", "Time", "Monte Carlo"], [MINT, BLUE, GOLD]):
        part = d[d.study == k]
        fig.add_scatter(x=part.ms, y=part.error, name=k, mode="markers",
                        marker=dict(color=color, size=10), text=part["count"],
                        hovertemplate="Count %{text}<br>%{x:.4f} ms<br>Error %{y:.6g}")
    show(fig, "Error and computation time across refinements")
    st.caption("Single-run timings on this machine. The formula is the reference. Monte Carlo uses the selected seed.")
    st.dataframe(d, hide_index=True)
    export(d, "validation")

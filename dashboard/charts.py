"""Plotly figures with shared axes, legends and interactive price markers."""
import numpy as np
import plotly.graph_objects as go

from .styles import MINT, GOLD, GREY, GRID, BLUE, SCALE


def chart(x, y, height=320):
    fig = go.Figure()
    fig.update_layout(
        template="plotly_dark", height=height, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font=dict(color=GREY, size=12),
        margin=dict(l=10, r=16, t=18, b=8), hovermode="x unified",
        legend=dict(orientation="h", y=1.04, yanchor="bottom"),
        xaxis=dict(title=x, gridcolor=GRID, zeroline=False),
        yaxis=dict(title=y, gridcolor=GRID, zerolinecolor=GRID),
    )
    return fig


def line(fig, x, y, name, color=MINT, dash="solid", dots=False, **extra):
    fig.add_scatter(x=x, y=y, name=name, mode="lines+markers" if dots else "lines",
                    line=dict(color=color, dash=dash, width=2.4),
                    hovertemplate="%{y:.6f}<extra></extra>", **extra)


def marker(fig, x, y):
    fig.add_vline(x=x, line_color=GREY, line_dash="dot", line_width=1)
    fig.add_scatter(x=[x], y=[y], mode="markers", marker=dict(color=MINT, size=10),
                    name="Current", showlegend=False, hovertemplate="%{y:.6f}<extra></extra>")


def pricing(curve, s, sol, mc):
    p = s.p
    fig = chart("Asset price", "Option value", 365)
    line(fig, curve.spot, curve.payoff, "Expiry payoff", GREY, "dash")
    line(fig, curve.spot, curve.pde, "PDE", fill="tonexty", fillcolor="rgba(89,222,196,.10)")
    subset = curve.iloc[::max(1, len(curve)//25)]
    fig.add_scatter(x=subset.spot, y=subset.formula, mode="markers", name="Formula",
                    marker=dict(symbol="circle-open", color=BLUE, size=7))
    fig.add_vline(x=p.K, line_dash="dot", line_color=GREY, annotation_text="Strike")
    marker(fig, p.S0, sol.price)
    fig.add_scatter(x=[p.S0], y=[mc.price], name="Monte Carlo", mode="markers",
                    marker=dict(color=GOLD, symbol="diamond", size=7),
                    error_y=dict(type="data", array=[mc.confidence_interval[1]-mc.price]))
    # Plotly includes off-screen prices when computing the default y range.
    lo = max(0, min(p.S0, p.K)-.55*p.K)
    hi = min(sol.grid.s_max, max(p.S0, p.K)+.55*p.K)
    visible = curve.loc[curve.spot.between(lo-sol.grid.h, hi+sol.grid.h),
                        ["payoff", "pde", "formula"]].to_numpy()
    bottom = min(0., visible.min(), mc.confidence_interval[0])
    top = max(visible.max(), mc.confidence_interval[1], sol.price)
    pad = max(top-bottom, .01)*.06
    fig.update_xaxes(range=[lo, hi])
    fig.update_yaxes(range=[bottom-pad, top+pad])
    return fig


def grid_plot(sol, surface):
    g = sol.grid
    # Bound the browser payload independently of the resolution used to solve.
    i = np.linspace(0, g.n_time, min(101, g.n_time+1), dtype=int)
    j = np.linspace(0, g.n_space-1, min(161, g.n_space), dtype=int)
    coords = dict(x=g.centers[j], y=g.times[i], z=sol.history[np.ix_(i, j)],
                  colorscale=SCALE, colorbar=dict(thickness=10),
                  hovertemplate="Spot %{x:.2f}<br>Years left %{y:.3f}<br>Value %{z:.4f}<extra></extra>")
    fig = chart("Asset price", "Years left", 435)
    if surface:
        fig.add_surface(**coords)
        fig.update_layout(scene=dict(xaxis_title="Spot", yaxis_title="Years left",
                                     zaxis_title="Price", camera_eye=dict(x=1.6,y=-1.7,z=1.1)))
    else:
        fig.add_heatmap(**coords)
    fig.update_layout(hovermode="closest")
    return fig


def interval(d, exact):
    fig = chart("Simulated paths", "Option price")
    fig.update_xaxes(type="log")
    line(fig, d.paths, d.low, "Lower bound", BLUE, showlegend=False)
    line(fig, d.paths, d.high, "95% interval", BLUE, fill="tonexty",
         fillcolor="rgba(137,170,255,.16)")
    line(fig, d.paths, d.price, "Estimate", dots=True)
    fig.add_hline(y=exact, line_color=GOLD, line_dash="dot", annotation_text="Formula")
    return fig

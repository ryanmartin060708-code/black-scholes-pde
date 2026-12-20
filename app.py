"""Launch with python -m streamlit run app.py."""
import streamlit as st

from dashboard import components as ui
from dashboard.calculations import Scenario, price_curve, summary
from dashboard.styles import CSS

st.set_page_config(page_title="Black–Scholes | Option Lab", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)


@st.cache_data(max_entries=4, show_spinner="Solving the price grid…")
def solve(p, kind, cells, steps, scheme, cutoff):
    return Scenario(p, kind, cells, steps, scheme, cutoff).solve(history=True)


s = ui.controls()
st.markdown(
    f'<div class="contract-title"><h1>European {s.kind} option</h1>'
    f'<span>{s.p.T:g} {"year" if s.p.T == 1 else "years"} to expiry'
    f' &nbsp; / &nbsp; {s.p.sigma:.1%} volatility &nbsp; / &nbsp; {s.p.r:.2%} rate</span></div>',
    unsafe_allow_html=True,
)
try:
    sol = solve(s.p, s.kind, s.cells, s.steps, s.scheme, s.cutoff)
    mc = s.simulator().price(s.kind)
except (ValueError, ArithmeticError) as exc:
    st.error(str(exc))
    st.stop()

row = summary(s, sol, mc)
metrics = st.container(key="quotes")
if mc.standard_error == 0:
    st.warning("No variation in simulated payoffs. A confidence interval is unreliable. Try more paths.")
if row["absolute_error"] > .01 or sol.values.min() < -1e-7:
    st.warning("Check grid accuracy. Try more cells and steps, a wider price range for high volatility, or upwind for oscillations.")

tabs = st.tabs(["Pricing", "PDE explorer", "Monte Carlo", "Sensitivity", "Validation"],
               key="section", on_change="rerun")
for tab, render in zip(tabs, [
    lambda: ui.pricing(s, sol, price_curve(s, sol), mc, row),
    lambda: ui.pde(s, sol, price_curve(s, sol)),
    lambda: ui.monte_carlo(s, row["formula"]),
    lambda: ui.sensitivity(s, row["formula"]),
    lambda: ui.validate(s),
]):
    if tab.open:
        with tab:
            render()

# Update the headline only after the current chart and CSVs have been emitted.
a, b, d = metrics.columns([1, 1, 1.2])
a.metric("PDE solver", f"{sol.price:,.6f}")
b.metric("Black–Scholes formula", f"{row['formula']:,.6f}")
d.metric("Monte Carlo", f"{mc.price:,.6f}", help=f"Standard error {mc.standard_error:.6g}")
a.caption(f"{s.cells:,} cells × {s.steps:,} steps · {s.scheme} scheme")
b.caption(f"Spot {s.p.S0:,.2f} · Strike {s.p.K:,.2f}")
if mc.standard_error:
    d.caption(f"95% interval  {row['low']:,.6f} – {row['high']:,.6f}")
else:
    d.caption("No observed variation")

"""Shared visual settings for Streamlit and Plotly."""
MINT = "#59dec4"
GOLD = "#ffc078"
BLUE = "#89aaff"
GREY = "#9eafc6"
GRID = "#253346"
SCALE = ["#15233e", "#34548a", "#268e9e", MINT, "#fde5aa"]

CSS = """
<style>
.block-container {padding-top:3.7rem; padding-bottom:2rem; max-width:1500px}
[data-testid="stSidebar"] .block-container {padding-top:2rem}
[data-testid="stMetric"] {background:#141e2b;border:1px solid #27364a;
  border-radius:12px;padding:12px 16px;font-variant-numeric:tabular-nums}
[data-testid="stMetricValue"] {font-size:clamp(1.25rem,2.1vw,2rem)}
.eyebrow {color:#59dec4;letter-spacing:.15em;font-weight:650;font-size:.75rem}
h1 {letter-spacing:-.045em}
@media(max-width:700px){
  .block-container {padding-inline:1rem}
  h1 {font-size:1.75rem}
  [role="tablist"] {gap:.6rem}
  [role="tab"] p {font-size:.78rem}
}
</style>
"""

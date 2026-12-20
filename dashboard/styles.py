"""Option Lab typography and chart palette.

Design guidance from unslop by Damir Sokolovsky (@heydamir), CC BY 4.0.
"""
MINT = "#6edac0"
GOLD = "#edb579"
BLUE = "#98aedd"
GREY = "#a8afb6"
GRID = "rgba(238,242,244,.08)"
SCALE = ["#1c2329", "#2b5159", "#328678", MINT, "#f6dfb0"]

CSS = """
<style>
:root {
    --hair: 1px solid rgba(237,240,241,.09);
    --secondary: #bcc2c7;
    --muted: #999fa6;
    --mono: 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
}
.stApp {font-family:'Segoe UI',system-ui,sans-serif;font-variant-numeric:tabular-nums}
.stApp [data-testid="stMainBlockContainer"] {
    padding:48px 32px 32px;max-width:1480px;container-type:inline-size;
}
.stApp [data-testid="stSidebar"] {background:#101214;border-right:var(--hair)}
@media(min-width:769px) {
  [data-testid="stSidebar"]:not([aria-expanded="false"]) {width:272px!important;max-width:272px!important}
}
[data-testid="stSidebarUserContent"] {padding:0 0 24px}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:12px}
.wordmark {font-size:17px;font-weight:600;padding-bottom:12px;margin-bottom:8px;border-bottom:var(--hair)}
.wordmark span {font-weight:400;color:var(--secondary)}
.stApp [data-testid="stWidgetLabel"] p, .stApp [role=tab] p {font:500 14px/20px 'Segoe UI',system-ui,sans-serif}
.stApp [data-testid="stCaptionContainer"] {opacity:1;color:#bcc2c7}
.stApp [data-testid="stCaptionContainer"] p {font:400 13px/20px 'Segoe UI',system-ui,sans-serif;color:#bcc2c7!important;opacity:1}
.stApp [data-testid="stNumberInput"] input {font:14px var(--mono)}
.stApp [data-testid="stSlider"] [data-testid="stTickBar"] {display:none}
.stApp :is(.st-key-spot_slider,.st-key-strike_slider) [data-testid="stSliderThumbValue"] {display:none}
.stApp :is(.st-key-spot_slider,.st-key-strike_slider) {margin-top:-12px;margin-bottom:-8px}
.stApp [data-testid="stSidebar"] [data-testid="stSlider"] {padding-bottom:0}
.stApp [data-baseweb="slider"] [role="slider"] {height:12px;width:12px}
.stApp [data-testid="stSliderThumbValue"] {font:13px var(--mono);color:var(--secondary)}
.stApp .contract-title {display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 24px}
.stApp .contract-title h1 {padding:0;font:500 32px/40px 'Segoe UI',system-ui,sans-serif;letter-spacing:-.02em}
.contract-title > span {color:var(--muted);font:13px/20px var(--mono)}
.stApp h3 {padding:0;font:500 20px/28px 'Segoe UI',system-ui,sans-serif}
.st-key-quotes {border-block:var(--hair);padding:16px 0}
.st-key-quotes [data-testid="stVerticalBlock"] {gap:4px}
.stApp [data-testid="stMetricLabel"] p {font:400 14px/20px 'Segoe UI',system-ui,sans-serif;color:var(--secondary)}
.stApp [data-testid="stMetricValue"] {font:400 clamp(18px,2.8cqw,32px)/1.25 var(--mono)}
.st-key-quotes [data-testid="stColumn"]:first-child [data-testid="stMetricValue"] {color:#6edac0}
.st-key-quotes [data-testid="stColumn"] + [data-testid="stColumn"] {border-left:var(--hair);padding-left:24px}
.st-key-diagnostics {padding:12px 0;border-bottom:var(--hair)}
.st-key-diagnostics [data-testid="stMetricValue"] {font:400 18px/24px var(--mono)}
.st-key-pricing_curve {padding:20px 24px 12px;background:#1a1d20;border:var(--hair);border-radius:16px}
.st-key-pricing_curve [data-testid="stVerticalBlock"] {gap:8px}
.stApp [role=tablist] {gap:24px}
.stApp [role=tab] {height:36px}
.stApp [role=tab]:not([aria-selected=true]) {color:var(--secondary)}
.stApp [role=tab]:hover {color:#edf0f1}
.stApp [data-testid="stDownloadButton"] button {border-radius:8px;border:var(--hair);background:#202326}
.stApp [data-testid="stDownloadButton"] button:hover {background:#292d30}
.stApp :is(button,[role=slider]):focus-visible {outline:2px solid #6edac0;outline-offset:2px}
@media(prefers-reduced-motion:no-preference){
  .stApp button {transition:color 160ms cubic-bezier(.22,1,.36,1),background-color 160ms cubic-bezier(.22,1,.36,1)}
}
@media(max-width:768px) {
  .stApp [data-testid="stMainBlockContainer"] {padding:56px 16px 24px}
}
@container (max-width:700px) {
  .stApp .contract-title h1 {font-size:24px;line-height:28px}
  .contract-title > span {font:13px/20px 'Segoe UI',system-ui,sans-serif}
  .st-key-pricing_curve {padding:12px}
  .st-key-quotes, .st-key-diagnostics {padding:8px 0}
  :is(.st-key-quotes,.st-key-diagnostics) [data-testid="stHorizontalBlock"] {display:grid;grid-template-columns:1fr;gap:8px}
  :is(.st-key-quotes,.st-key-diagnostics) [data-testid="stColumn"] {width:100%!important;padding:0!important;border:0!important}
  .st-key-quotes [data-testid="stColumn"]:not(:last-child) [data-testid="stCaptionContainer"] {display:none}
  .st-key-quotes [data-testid="stVerticalBlock"] {gap:0}
  .stApp [data-testid="stMetric"] {display:grid!important;grid-template-columns:1fr auto;align-items:center}
  .stApp [data-testid="stMetricValue"] {text-align:right}
  .st-key-quotes [data-testid="stCaptionContainer"] {text-align:right}
  .stApp [role=tablist] {flex-wrap:wrap}
  .stApp [data-baseweb="tab-highlight"] {display:none}
  .stApp [role=tab][aria-selected="true"] {box-shadow:inset 0 -2px #6edac0}
  .stApp [data-testid="stMetricValue"] {font-size:16px;flex-shrink:0}
  .stApp [role=tablist] {gap:8px;justify-content:space-between}
  .stApp [role=tab] p {font-size:12px}
  .stApp h3 {font-size:17px}
}
</style>
"""

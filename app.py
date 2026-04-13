import html
import json
import os
from typing import Optional

import streamlit as st
import streamlit.components.v1 as components
import matplotlib.pyplot as plt
from dotenv import load_dotenv

load_dotenv()

# CSS as a plain string — <style> inside st.markdown is stripped/escaped by Streamlit and shows as raw text.
FINA_APP_CSS = r"""
:root {
    --fina-bg: #0d1117;
    --fina-surface: #161b22;
    --fina-surface2: #1c2128;
    --fina-border: rgba(0, 200, 150, 0.18);
    --fina-accent: #00c896;
    --fina-accent-dim: rgba(0, 200, 150, 0.12);
    --fina-text: #f0f3f6;
    --fina-muted: #8b949e;
    --fina-danger: #f85149;
    --fina-warn: #d29922;
    --fina-ok: #3fb950;
}

html, body, .stApp {
    background-color: var(--fina-bg) !important;
    font-family: "DM Sans", system-ui, sans-serif !important;
}

[data-testid="stAppViewContainer"],
section[data-testid="stMain"] {
    background-color: var(--fina-bg) !important;
}

/* Streamlit top bar — Deploy, menu, settings */
.stApp > header,
[data-testid="stHeader"],
header[data-testid="stHeader"] {
    background-color: var(--fina-bg) !important;
    background-image: none !important;
    border-bottom: 1px solid var(--fina-border) !important;
}
[data-testid="stDecoration"] {
    background-color: var(--fina-bg) !important;
}
[data-testid="stToolbar"],
[data-testid="stToolbarActions"] {
    background-color: transparent !important;
}
[data-testid="stHeader"] button,
[data-testid="stToolbar"] button,
[data-testid="stToolbar"] [data-testid="baseButton-header"] {
    color: var(--fina-text) !important;
}
[data-testid="stHeader"] svg,
[data-testid="stToolbar"] svg {
    fill: var(--fina-muted) !important;
    color: var(--fina-muted) !important;
}
[data-testid="stHeader"] a,
[data-testid="stToolbar"] a {
    color: var(--fina-accent) !important;
}

.block-container {
    background-color: var(--fina-bg) !important;
    max-width: 1080px !important;
    padding-top: 0.5rem !important;
    padding-bottom: 3rem !important;
}

[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"],
[data-testid="column"],
[data-testid="stMarkdownContainer"],
[data-testid="stContainer"] {
    background-color: transparent !important;
}

/* Sidebar — distinct panel */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #010409 0%, #0d1117 100%) !important;
    border-right: 1px solid var(--fina-border) !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] .stMarkdown {
    color: var(--fina-muted) !important;
}

footer {
    background-color: var(--fina-bg) !important;
    visibility: hidden;
}

hr {
    border: none !important;
    border-top: 1px solid var(--fina-border) !important;
    margin: 1.75rem 0 !important;
}

/* Headings */
h1, h2, h3 {
    font-family: "DM Sans", system-ui, sans-serif !important;
    color: var(--fina-text) !important;
    font-weight: 600 !important;
}
h2 { letter-spacing: -0.02em !important; }
h3 { font-size: 1.05rem !important; }

/* Section blocks (HTML) */
.fina-hero {
    text-align: center;
    padding: 2rem 1rem 2.25rem;
    margin-bottom: 0.25rem;
    border-bottom: 1px solid var(--fina-border);
    background: radial-gradient(ellipse 80% 60% at 50% -20%, rgba(0, 200, 150, 0.08), transparent);
}
.fina-badge {
    display: inline-block;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--fina-accent);
    background: var(--fina-accent-dim);
    border: 1px solid rgba(0, 200, 150, 0.25);
    border-radius: 999px;
    padding: 5px 14px;
    margin-bottom: 1rem;
}
.fina-hero h1 {
    font-size: clamp(1.85rem, 4vw, 2.5rem);
    font-weight: 700;
    letter-spacing: -0.035em;
    margin: 0 0 0.5rem;
    color: #fff !important;
    line-height: 1.15;
    border: none !important;
}
.fina-hero .fina-tagline {
    font-size: 1rem;
    color: var(--fina-muted);
    margin: 0;
    font-weight: 400;
    max-width: 28rem;
    margin-left: auto;
    margin-right: auto;
    line-height: 1.55;
}

.fina-section-head {
    margin: 2rem 0 1.1rem;
}
.fina-eyebrow {
    font-size: 0.6875rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--fina-accent);
    margin: 0 0 0.4rem;
}
.fina-title {
    font-size: 1.35rem;
    font-weight: 600;
    color: var(--fina-text);
    margin: 0;
    letter-spacing: -0.02em;
}
.fina-subtitle {
    font-size: 0.875rem;
    color: var(--fina-muted);
    margin: 0.45rem 0 0;
    line-height: 1.55;
}

.fina-card {
    background: var(--fina-surface);
    border: 1px solid var(--fina-border);
    border-radius: 12px;
    padding: 1rem 1.15rem;
    margin-bottom: 1rem;
}
.fina-card--strategy p { margin: 0 0 0.5rem; color: var(--fina-muted); font-size: 0.875rem; line-height: 1.55; }
.fina-card--strategy p:last-child { margin-bottom: 0; }
.fina-pill-row { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 0.75rem; }
.fina-pill {
    font-size: 0.75rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 6px;
    background: var(--fina-surface2);
    color: var(--fina-text);
    border: 1px solid var(--fina-border);
}
.fina-pill--accent { color: var(--fina-accent); border-color: rgba(0, 200, 150, 0.35); }

.fina-insight-card {
    background: var(--fina-surface);
    border: 1px solid var(--fina-border);
    border-radius: 12px;
    padding: 1.25rem 1.35rem;
    border-left: 3px solid var(--fina-accent);
}
.fina-insight-text {
    color: #e6edf3;
    font-size: 0.92rem;
    line-height: 1.65;
    margin: 0;
    white-space: pre-wrap;
}

.fina-insight-empty {
    background: linear-gradient(145deg, rgba(0, 200, 150, 0.07) 0%, var(--fina-surface) 55%);
    border: 1px dashed rgba(0, 200, 150, 0.35);
    border-radius: 14px;
    padding: 1.5rem 1.25rem 1.35rem;
    margin-bottom: 1rem;
    text-align: center;
}
.fina-insight-empty-icon {
    font-size: 1.6rem;
    line-height: 1;
    margin-bottom: 0.45rem;
    opacity: 0.95;
}
.fina-insight-empty-title {
    font-size: 1.08rem;
    font-weight: 600;
    color: var(--fina-text);
    margin: 0 0 0.4rem;
    letter-spacing: -0.02em;
}
.fina-insight-empty-desc {
    font-size: 0.875rem;
    color: var(--fina-muted);
    margin: 0 auto;
    line-height: 1.55;
    max-width: 28rem;
}

.fina-market-wrap {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(132px, 1fr));
    gap: 10px;
    margin-bottom: 0.25rem;
}
.fina-mkt-card {
    background: var(--fina-surface);
    border: 1px solid var(--fina-border);
    border-radius: 10px;
    padding: 12px 11px;
    min-width: 0;
    transition: border-color 0.15s ease;
}
.fina-mkt-card:hover { border-color: rgba(0, 200, 150, 0.35); }
.fina-mkt-name {
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--fina-muted);
    margin: 0 0 8px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.fina-mkt-line { font-size: 0.8125rem; font-weight: 600; margin: 0 0 3px; }
.fina-mkt-hint { font-size: 0.65rem; font-weight: 400; color: #484f58; }

.fina-sidebar-brand {
    padding: 0.25rem 0 1rem;
    border-bottom: 1px solid var(--fina-border);
    margin-bottom: 1rem;
}
.fina-sidebar-brand h3 {
    font-size: 1.15rem !important;
    margin: 0 0 4px !important;
    color: var(--fina-text) !important;
}
.fina-sidebar-brand p { margin: 0; font-size: 0.8125rem; color: var(--fina-muted); line-height: 1.45; }

.fina-step {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 8px 0;
    border-bottom: 1px solid rgba(48, 54, 61, 0.6);
}
.fina-step:last-child { border-bottom: none; }
.fina-step-num {
    flex-shrink: 0;
    font-size: 0.65rem;
    font-weight: 700;
    color: var(--fina-accent);
    background: var(--fina-accent-dim);
    border-radius: 6px;
    padding: 4px 8px;
    margin-top: 2px;
}
.fina-step-txt { font-size: 0.8125rem; color: #c9d1d9; line-height: 1.45; }

/* Buttons */
.stButton > button {
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-family: "DM Sans", system-ui, sans-serif !important;
    transition: background 0.15s ease, border-color 0.15s ease !important;
}
.stButton > button[kind="primary"],
[data-testid="baseButton-primary"] {
    background-color: var(--fina-accent) !important;
    color: #04120d !important;
    border: none !important;
}
.stButton > button[kind="primary"]:hover {
    background-color: #33d4ae !important;
    color: #04120d !important;
}
.stButton > button[kind="secondary"] {
    background: var(--fina-surface) !important;
    color: var(--fina-text) !important;
    border: 1px solid var(--fina-border) !important;
}
.stButton > button[kind="secondary"]:hover {
    border-color: rgba(0, 200, 150, 0.45) !important;
    background: var(--fina-surface2) !important;
}

/* Inputs */
[data-testid="stTextInput"] input,
[data-testid="stTextInput"] textarea {
    background-color: var(--fina-surface) !important;
    color: var(--fina-text) !important;
    border: 1px solid rgba(0, 200, 150, 0.35) !important;
    border-radius: 8px !important;
    caret-color: var(--fina-accent) !important;
    font-family: "DM Sans", system-ui, sans-serif !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextInput"] input:focus-visible,
[data-testid="stTextInput"] textarea:focus,
[data-testid="stTextInput"] textarea:focus-visible {
    border-color: var(--fina-accent) !important;
    box-shadow: 0 0 0 1px var(--fina-accent) !important;
    outline: none !important;
}
[data-testid="stTextInput"] input:invalid,
[data-testid="stTextInput"] textarea:invalid {
    border-color: rgba(0, 200, 150, 0.35) !important;
    box-shadow: none !important;
}

[data-testid="stNumberInput"] input {
    background-color: var(--fina-surface) !important;
    color: var(--fina-text) !important;
    border-radius: 8px !important;
}
[data-testid="stNumberInput"] input:focus,
[data-testid="stNumberInput"] input:focus-visible {
    border-color: var(--fina-accent) !important;
    box-shadow: 0 0 0 1px var(--fina-accent) !important;
    outline: none !important;
}

[data-testid="stSelectbox"] > div > div {
    background-color: var(--fina-surface) !important;
    border-color: var(--fina-border) !important;
    border-radius: 8px !important;
    color: var(--fina-text) !important;
}

[data-testid="stForm"] {
    background-color: var(--fina-surface) !important;
    border: 1px solid var(--fina-border) !important;
    border-radius: 12px !important;
    padding: 0.85rem 1rem 1rem !important;
}

[data-testid="stChatMessage"] {
    background-color: var(--fina-surface) !important;
    border: 1px solid var(--fina-border) !important;
    border-radius: 12px !important;
}
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] span {
    color: #e6edf3 !important;
}
[data-testid="stChatMessage"] .stMarkdown,
[data-testid="stChatMessage"] .stMarkdown p {
    color: #e6edf3 !important;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: var(--fina-surface) !important;
    border: 1px solid var(--fina-border) !important;
    border-radius: 12px !important;
    padding: 14px 16px !important;
}
[data-testid="stMetric"] label { color: var(--fina-muted) !important; }
[data-testid="stMetric"] [data-testid="stMetricValue"] { color: var(--fina-text) !important; }

/* Alerts — calm, on-brand */
[data-testid="stAlert"] {
    background-color: var(--fina-surface) !important;
    border: 1px solid var(--fina-border) !important;
    border-radius: 10px !important;
    color: var(--fina-text) !important;
}
[data-testid="stNotification"] {
    background-color: var(--fina-surface) !important;
}

/* Expanders */
[data-testid="stExpander"] {
    background-color: var(--fina-surface) !important;
    border: 1px solid var(--fina-border) !important;
    border-radius: 10px !important;
    margin-bottom: 8px !important;
}
[data-testid="stExpander"] summary {
    font-weight: 600 !important;
    color: var(--fina-text) !important;
}

[data-testid="stDataFrame"] { background-color: var(--fina-surface) !important; }
pre, code { background-color: var(--fina-surface2) !important; color: #c9d1d9 !important; }

/* Checkbox & spinner text */
.stCheckbox label, label[data-testid="stWidgetLabel"] {
    color: var(--fina-muted) !important;
    font-size: 0.875rem !important;
}
"""


def _inject_fina_theme() -> None:
    """Inject font + CSS into the parent document (Streamlit main frame)."""
    font_href = (
        "https://fonts.googleapis.com/css2?family=DM+Sans"
        ":ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&display=swap"
    )
    css_js = json.dumps(FINA_APP_CSS)
    href_js = json.dumps(font_href)
    components.html(
        f"""
<script>
(function () {{
  try {{
    var doc = window.parent.document;
    if (!doc.getElementById("fina-app-font")) {{
      var a = doc.createElement("link");
      a.rel = "preconnect";
      a.href = "https://fonts.googleapis.com";
      doc.head.appendChild(a);
      var b = doc.createElement("link");
      b.rel = "preconnect";
      b.href = "https://fonts.gstatic.com";
      b.crossOrigin = "anonymous";
      doc.head.appendChild(b);
      var link = doc.createElement("link");
      link.id = "fina-app-font";
      link.rel = "stylesheet";
      link.href = {href_js};
      doc.head.appendChild(link);
    }}
    if (!doc.getElementById("fina-app-theme")) {{
      var style = doc.createElement("style");
      style.id = "fina-app-theme";
      style.appendChild(doc.createTextNode({css_js}));
      doc.head.appendChild(style);
    }}
  }} catch (e) {{}}
}})();
</script>
""",
        height=0,
        width=0,
        scrolling=False,
    )


st.set_page_config(
    page_title="Fina Finance AI",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

_inject_fina_theme()

# Session State
if "result"        not in st.session_state: st.session_state.result        = None
if "savings"       not in st.session_state: st.session_state.savings       = None
if "graph_values"  not in st.session_state: st.session_state.graph_values  = None
if "calculated"    not in st.session_state: st.session_state.calculated    = False
if "ai_insight"    not in st.session_state: st.session_state.ai_insight    = None
if "chat_history"  not in st.session_state: st.session_state.chat_history  = []
if "chat_profile"  not in st.session_state: st.session_state.chat_profile  = {}

from finance import (
    init_db, calculate_savings, investment_plan,
    save_user, get_market_data, get_ai_insights, get_chat_response
)

init_db()

INVEST_PCT_MAP = {
    "Beginner"     : 0.30,
    "Intermediate" : 0.50,
    "Advanced"     : 0.70,
}

GROQ_READY = bool(os.getenv("GROQ_API_KEY"))


def _section_header(eyebrow: str, title: str, subtitle: Optional[str] = None) -> None:
    sub_html = f'<p class="fina-subtitle">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f'<div class="fina-section-head"><p class="fina-eyebrow">{eyebrow}</p>'
        f'<h2 class="fina-title">{title}</h2>{sub_html}</div>',
        unsafe_allow_html=True,
    )


# Sidebar
with st.sidebar:
    st.markdown(
        """
        <div class="fina-sidebar-brand">
            <h3>Fina</h3>
            <p>Personal finance clarity for Indian investors — plan, project, and ask.</p>
        </div>
        <p class="fina-eyebrow" style="margin-bottom:10px;">How it works</p>
        <div>
            <div class="fina-step"><span class="fina-step-num">01</span>
                <span class="fina-step-txt">Enter monthly income and expenses.</span></div>
            <div class="fina-step"><span class="fina-step-num">02</span>
                <span class="fina-step-txt">Choose your investor comfort level.</span></div>
            <div class="fina-step"><span class="fina-step-num">03</span>
                <span class="fina-step-txt">Calculate your path to ₹1 Crore.</span></div>
            <div class="fina-step"><span class="fina-step-num">04</span>
                <span class="fina-step-txt">Review insights and chat with Fina.</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("")
    if GROQ_READY:
        st.markdown(
            """
            <div style="display:flex;align-items:center;gap:10px;padding:12px 14px;border-radius:10px;
                border:1px solid rgba(0,200,150,0.28);background:rgba(0,200,150,0.06);margin-top:8px;">
                <div style="width:8px;height:8px;border-radius:50%;background:#00c896;flex-shrink:0;"></div>
                <div>
                    <div style="font-size:0.7rem;font-weight:600;letter-spacing:0.12em;text-transform:uppercase;
                        color:#8b949e;">AI engine</div>
                    <div style="font-size:0.9rem;font-weight:700;color:#00c896;letter-spacing:0.04em;">Groq</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.error("GROQ_API_KEY missing in .env")
        st.caption("Add GROQ_API_KEY=your_key to .env")
        st.markdown("[Get a free API key](https://console.groq.com/)", unsafe_allow_html=True)

# Header
st.markdown(
    """
    <div class="fina-hero">
        <div class="fina-badge">AI · Live benchmarks · No cost</div>
        <h1>Fina <span style="color:#00c896;">Finance</span></h1>
        <p class="fina-tagline">Build a clear monthly plan from your cash flow to a ₹1 Crore goal —
        with market context and an advisor you can talk to.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# SECTION 1: Live Market Snapshot
_section_header("Markets", "Live snapshot", "Recent day move and five-year return (where data is available).")

with st.spinner("Fetching market data..."):
    market_data = get_market_data()

if market_data:
    cards_html = '<div class="fina-market-wrap">'
    for name, data in market_data.items():
        today  = data["today_pct"]
        fiveyr = data["fiveyr_pct"]
        t_color = "#3fb950" if today >= 0 else "#f85149"
        f_color = "#3fb950" if fiveyr >= 0 else "#f85149"
        t_sym = "▲" if today >= 0 else "▼"
        f_sym = "▲" if fiveyr >= 0 else "▼"
        safe_name = html.escape(name)
        cards_html += f"""
        <div class="fina-mkt-card">
            <p class="fina-mkt-name">{safe_name}</p>
            <p class="fina-mkt-line" style="color:{t_color};">
               {t_sym} {abs(today):.2f}%
               <span class="fina-mkt-hint"> 1D</span>
            </p>
            <p class="fina-mkt-line" style="color:{f_color};margin-bottom:0;">
               {f_sym} {abs(fiveyr):.1f}%
               <span class="fina-mkt-hint"> 5Y</span>
            </p>
        </div>"""
    cards_html += "</div>"
    st.markdown(cards_html, unsafe_allow_html=True)
else:
    st.info("Market data is unavailable right now. Try again in a moment.")

st.markdown("---")

# SECTION 2: Input Panel
_section_header("Plan inputs", "Your cash flow", "Figures are monthly. We use them to estimate savings and SIP.")

col1, col2 = st.columns(2)
with col1:
    income = st.number_input("Monthly income (₹)", min_value=0.0, value=50000.0, step=5000.0)
with col2:
    expenses = st.number_input("Monthly expenses (₹)", min_value=0.0, value=30000.0, step=5000.0)

if income > 0:
    savings_rate = ((income - expenses) / income) * 100
    if savings_rate >= 30:
        st.success(f"Great! You are saving {savings_rate:.1f}% of your income.")
    elif savings_rate >= 15:
        st.warning(f"Saving {savings_rate:.1f}%. Try to push towards 30%.")
    elif savings_rate >= 0:
        st.error(f"Low savings rate: {savings_rate:.1f}%. Review your expenses.")
    else:
        st.error("Expenses exceed income - you are running at a deficit.")

st.markdown("")
choice = st.selectbox(
    "Choose Your Investor Level",
    ["1", "2", "3"],
    format_func=lambda x: {
        "1": "Beginner  - Low Risk (PPF, FD, Index SIP)",
        "2": "Intermediate - Medium Risk (ELSS, REITs, ETFs)",
        "3": "Advanced - High Risk (Direct Equity, Small Cap, Crypto)"
    }[x]
)

# SECTION 3: Calculate
if st.button("Calculate my plan", use_container_width=True, type="primary"):
    savings = calculate_savings(income, expenses)
    result  = investment_plan(savings, choice)

    graph_values = None
    if "return_rate" in result and result["investment"] > 0:
        years        = list(range(1, 6))
        values       = []
        inv          = result["investment"]
        monthly_rate = result["return_rate"] / 12
        for y in years:
            amount = 0
            for _ in range(y * 12):
                amount = (amount + inv) * (1 + monthly_rate)
            values.append(round(amount, 2))
        graph_values = {"years": years, "values": values}

    st.session_state.result       = result
    st.session_state.savings      = savings
    st.session_state.graph_values = graph_values
    st.session_state.calculated   = True
    st.session_state.ai_insight   = None
    st.session_state.chat_profile = {
        "income"      : income,
        "expenses"    : expenses,
        "savings"     : savings,
        "investment"  : result["investment"],
        "level"       : result["level"],
        "risk"        : result["risk"],
        "return_rate" : result["return_rate"],
        "years_needed": result["years_needed"],
        "future_value": result["future_value"],
    }
    save_user(income, expenses, savings, result["investment"], result["years_needed"])

if st.session_state.calculated and st.session_state.result:

    result  = st.session_state.result
    savings = st.session_state.savings

    # SECTION 4: Results
    st.markdown("---")
    _section_header(
        "Results",
        "Your plan at a glance",
        "Figures are illustrative projections, not guarantees. Past returns do not predict future performance.",
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Monthly savings", f"₹{savings:,.0f}")
    col2.metric("Monthly SIP", f"₹{result['investment']:,.0f}")
    col3.metric("Years to ₹1 Cr", str(result["years_needed"]))
    col4.metric("5-yr projection", f"₹{result['future_value']:.0f}")

    st.markdown(
        f"""
        <div class="fina-card fina-card--strategy">
            <div class="fina-pill-row">
                <span class="fina-pill fina-pill--accent">{html.escape(result["level"])}</span>
                <span class="fina-pill">{html.escape(result["risk"])}</span>
            </div>
            <p><strong style="color:#f0f3f6;">Strategy</strong></p>
            <p>{html.escape(result["plan"])}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # SECTION 5: Investment Options
    st.markdown("---")
    _section_header(
        "Ideas",
        f"Options for {result['level']} investors",
        f"Allocation guideline: about ₹{result['investment']:,.0f}/month "
        f"({int(INVEST_PCT_MAP[result['level']] * 100)}% of estimated savings). Tap a row for detail.",
    )
    for opt in result["options"]:
        with st.expander(f"{opt['name']}"):
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**What it is:** {opt['description']}")
                st.markdown(f"**Expected Returns:** {opt['returns']}")
            with col_b:
                st.markdown(f"**Minimum Investment:** {opt['min_invest']}")
                st.markdown(f"**Risk Level:** {opt['risk']}")
                st.markdown(f"**Where to invest:** {opt['where']}")

    # SECTION 6: Growth Graph
    st.markdown("---")
    _section_header("Projection", "Growth chart", "Compound growth of your monthly SIP at the assumed return for your level.")

    if st.session_state.graph_values:
        if st.checkbox("Show 5-year growth chart"):
            gv  = st.session_state.graph_values
            fig, ax = plt.subplots(figsize=(8, 4))
            fig.patch.set_facecolor("#0d1117")
            ax.set_facecolor("#161b22")
            ax.plot(gv["years"], gv["values"], marker="o", color="#00c896", linewidth=2.5)
            ax.fill_between(gv["years"], gv["values"], alpha=0.12, color="#00c896")
            for x, y in zip(gv["years"], gv["values"]):
                ax.annotate(f"₹{y/1e5:.1f}L", (x, y), textcoords="offset points",
                            xytext=(0, 10), ha="center", fontsize=8.5, color="#e8e8e8")
            ax.set_title("Projected portfolio growth (monthly SIP, compounded)",
                         fontsize=12, color="#e8e8e8")
            ax.set_xlabel("Year", color="#888888")
            ax.set_ylabel("Amount (₹)", color="#888888")
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x/1e5:.0f}L"))
            ax.tick_params(colors="#888888")
            ax.set_xticks(gv["years"])
            ax.grid(True, linestyle="--", alpha=0.2, color="#444444")
            for spine in ax.spines.values():
                spine.set_edgecolor("#333333")
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
    else:
        st.info("Investment is ₹0 — adjust income or expenses to see a projection.")

    # SECTION 7: AI Insights (explicit button — reliable; scroll-based reload was flaky)
    st.markdown("---")
    _section_header(
        "Advisor",
        "Personalised insights",
        "Four concise takeaways from Fina, based on the plan you calculated above.",
    )

    if not GROQ_READY:
        st.warning("Add your GROQ_API_KEY to the .env file to unlock AI insights.")
    else:
        if st.session_state.ai_insight is None:
            st.markdown(
                """
                <div class="fina-insight-empty">
                    <div class="fina-insight-empty-icon" aria-hidden="true">✦</div>
                    <p class="fina-insight-empty-title">Ready when you are</p>
                    <p class="fina-insight-empty-desc">
                        One tap sends your latest numbers to the model (income, savings, SIP, timeline).
                        Nothing is stored on our servers beyond what Groq processes for this request.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Generate personalised insights", type="primary", use_container_width=True):
                with st.spinner("Fina is drafting your insights…"):
                    try:
                        st.session_state.ai_insight = get_ai_insights(
                            income       = income,
                            expenses     = expenses,
                            savings      = savings,
                            investment   = result["investment"],
                            level        = result["level"],
                            years_needed = result["years_needed"],
                            future_value = result["future_value"],
                        )
                        st.rerun()
                    except Exception as e:
                        st.error(f"Could not load insights: {e}")
        else:
            st.markdown(
                '<p class="fina-eyebrow" style="margin:0 0 0.5rem;">Your snapshot</p>',
                unsafe_allow_html=True,
            )
            _safe_insight = html.escape(st.session_state.ai_insight).replace("\n", "<br>")
            st.markdown(
                f'<div class="fina-insight-card"><div class="fina-insight-text">{_safe_insight}</div></div>',
                unsafe_allow_html=True,
            )
            _b1, _b2 = st.columns(2)
            with _b1:
                if st.button("Refresh insights", type="secondary", use_container_width=True):
                    with st.spinner("Refreshing…"):
                        try:
                            st.session_state.ai_insight = get_ai_insights(
                                income       = income,
                                expenses     = expenses,
                                savings      = savings,
                                investment   = result["investment"],
                                level        = result["level"],
                                years_needed = result["years_needed"],
                                future_value = result["future_value"],
                            )
                            st.rerun()
                        except Exception as e:
                            st.error(f"Could not refresh: {e}")
            with _b2:
                if st.button("Clear and start over", type="secondary", use_container_width=True):
                    st.session_state.ai_insight = None
                    st.rerun()

    # SECTION 8: Save notice (no raw numbers — privacy)
    st.markdown("---")
    _section_header("History", "Your plan on this device", "We keep a local copy when you calculate — not shown here.")

# SECTION 9: Fina Chatbot
st.markdown("---")
_section_header(
    "Conversation",
    "Chat with Fina",
    "Answers use your saved plan when available; you can still ask general questions.",
)

if not GROQ_READY:
    st.warning("Add GROQ_API_KEY to your .env file to chat with Fina.")
else:
    if st.session_state.chat_profile:
        st.caption("Fina uses your **latest calculated plan** for context (no chat history is uploaded).")
    else:
        st.caption("Run **Calculate my plan** so Fina can tailor answers to your numbers.")

    if not st.session_state.chat_history:
        st.markdown(
            '<p class="fina-subtitle" style="margin:0 0 0.75rem;">Suggested questions</p>',
            unsafe_allow_html=True,
        )
        suggestions = [
            "Is my savings rate good enough?",
            "What should I start with first?",
            "ELSS vs PPF — how do I choose?",
            "How much emergency fund do I need?",
            "What is SGB and is it worth it?",
        ]
        row1 = st.columns(3)
        row2 = st.columns(3)
        sug_cols = [row1[0], row1[1], row1[2], row2[0], row2[1]]
        for idx, q in enumerate(suggestions):
            if sug_cols[idx].button(q, use_container_width=True, key=f"fina_sug_{idx}"):
                st.session_state.chat_history.append({"role": "user", "content": q})
                with st.spinner("Fina is thinking..."):
                    try:
                        reply = get_chat_response(
                            messages = st.session_state.chat_history,
                            profile  = st.session_state.chat_profile,
                        )
                        st.session_state.chat_history.append({"role": "assistant", "content": reply})
                    except Exception as e:
                        st.session_state.chat_history.append(
                            {"role": "assistant", "content": f"Sorry, something went wrong: {e}"}
                        )
                st.rerun()

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"], avatar="💬" if msg["role"] == "user" else "💰"):
            st.write(msg["content"])

    with st.form("fina_chat_form", clear_on_submit=True):
        _c_in, _c_btn = st.columns([5, 1])
        with _c_in:
            _prompt = st.text_input(
                "Message",
                placeholder="Ask Fina anything about your finances…",
                label_visibility="collapsed",
                key="fina_chat_text",
            )
        with _c_btn:
            _submitted = st.form_submit_button("Send message", use_container_width=True, type="primary")

    if _submitted:
        _text = (_prompt or "").strip()
        if _text:
            st.session_state.chat_history.append({"role": "user", "content": _text})
            with st.spinner("Fina is thinking…"):
                try:
                    _reply = get_chat_response(
                        messages = st.session_state.chat_history,
                        profile  = st.session_state.chat_profile,
                    )
                    st.session_state.chat_history.append({"role": "assistant", "content": _reply})
                except Exception as _e:
                    st.session_state.chat_history.append(
                        {"role": "assistant", "content": f"Sorry, something went wrong: {_e}"}
                    )
            st.rerun()

    if st.session_state.chat_history:
        if st.button("Clear conversation", type="secondary"):
            st.session_state.chat_history = []
            st.rerun()
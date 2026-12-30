"""Shared responsive visual system for the BTC Intelligence Terminal."""
import streamlit as st
import plotly.io as pio


def apply_terminal_theme() -> None:
    """Apply a compact, consistent research-terminal theme."""
    terminal_template = pio.templates["plotly_dark"]
    terminal_template.layout.update(
        paper_bgcolor="#0b1119",
        plot_bgcolor="#111b28",
        font=dict(color="#dce5ef", family="Arial, sans-serif", size=12),
        title=dict(font=dict(color="#e8eef5", size=15)),
        xaxis=dict(gridcolor="#263648", zerolinecolor="#34485d", linecolor="#34485d"),
        yaxis=dict(gridcolor="#263648", zerolinecolor="#34485d", linecolor="#34485d"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#c3cfdb")),
        margin=dict(l=36, r=18, t=52, b=34),
    )
    pio.templates["btc_terminal"] = terminal_template
    pio.templates.default = "btc_terminal"
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
            --btc-bg: #0b1119;
            --btc-panel: #121c28;
            --btc-panel-soft: #162333;
            --btc-line: #29394b;
            --btc-text: #e8eef5;
            --btc-muted: #91a2b5;
            --btc-amber: #e8b45f;
            --btc-cyan: #6bc6d5;
            --btc-green: #67c99b;
        }
        html, body, [data-testid="stAppViewContainer"] {
            background: var(--btc-bg);
        }
        .stApp {
            color: var(--btc-text);
            background: linear-gradient(180deg, #0b1119 0%, #0d1520 100%);
        }
        [data-testid="stHeader"] {
            background: rgba(11, 17, 25, .94);
            border-bottom: 1px solid rgba(75, 96, 120, .22);
        }
        [data-testid="stToolbar"] { right: 1rem; }
        [data-testid="stSidebar"] {
            background: #0a121c;
            border-right: 1px solid var(--btc-line);
        }
        [data-testid="stSidebar"] > div:first-child { padding-top: .8rem; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: var(--btc-muted);
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a {
            border-radius: 6px;
            padding: .42rem .6rem;
            margin: .08rem 0;
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
            background: #172638;
        }
        .block-container {
            max-width: 1440px;
            padding: 1.45rem 2rem 2.5rem;
        }
        h1, h2, h3 {
            color: var(--btc-text);
            letter-spacing: -.025em;
            line-height: 1.2;
        }
        h1 { font-size: clamp(1.55rem, 2.5vw, 2.05rem); font-weight: 680; margin-bottom: .35rem; }
        h2 { font-size: 1.28rem; font-weight: 640; margin-top: 1.25rem; }
        h3 { font-size: 1.02rem; font-weight: 620; margin-top: 1rem; }
        p, li { color: #c3cfdb; }
        [data-testid="stCaptionContainer"] p {
            color: var(--btc-muted);
            font-size: .76rem;
            line-height: 1.45;
        }
        [data-testid="stMetric"] {
            min-width: 0;
            background: var(--btc-panel);
            border: 1px solid var(--btc-line);
            border-radius: 7px;
            padding: .72rem .85rem;
        }
        [data-testid="stMetricLabel"] p {
            color: var(--btc-muted);
            font-size: .68rem;
            letter-spacing: .07em;
            text-transform: uppercase;
        }
        [data-testid="stMetricValue"] {
            color: var(--btc-text);
            font-size: clamp(1.05rem, 1.7vw, 1.45rem);
            font-variant-numeric: tabular-nums;
            overflow-wrap: anywhere;
        }
        [data-testid="stAlert"] { border-radius: 7px; }
        [data-testid="stExpander"] {
            background: rgba(18, 28, 40, .72);
            border: 1px solid var(--btc-line);
            border-radius: 7px;
        }
        [data-testid="stExpander"] summary { min-height: 2.55rem; }
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            max-width: 100%;
            border: 1px solid var(--btc-line);
            border-radius: 7px;
            overflow: hidden;
        }
        [data-baseweb="select"] > div,
        [data-baseweb="input"] > div,
        [data-baseweb="textarea"] > div {
            background: var(--btc-panel);
            border-color: var(--btc-line);
        }
        [data-testid="stPlotlyChart"] { width: 100%; min-width: 0; }
        button, [role="tab"] { touch-action: manipulation; }
        .btc-brand {
            padding: .15rem .2rem .85rem;
            border-bottom: 1px solid var(--btc-line);
            margin-bottom: .8rem;
        }
        .btc-brand-mark {
            color: var(--btc-amber);
            font-size: .65rem;
            font-weight: 800;
            letter-spacing: .16em;
        }
        .btc-brand-name {
            color: var(--btc-text);
            font-size: 1rem;
            font-weight: 750;
            letter-spacing: -.025em;
            margin-top: .22rem;
        }
        .btc-brand-sub {
            color: var(--btc-muted);
            font-size: .63rem;
            letter-spacing: .1em;
            text-transform: uppercase;
            margin-top: .2rem;
        }
        .btc-eyebrow, .btc-section-label {
            color: var(--btc-cyan);
            font-size: .65rem;
            font-weight: 780;
            letter-spacing: .14em;
            text-transform: uppercase;
        }
        .btc-hero {
            background: linear-gradient(115deg, #17283a, #111b28 72%);
            border: 1px solid #2b4054;
            border-radius: 9px;
            padding: 1.2rem 1.35rem;
            margin: .1rem 0 1rem;
        }
        .btc-hero h1 {
            font-size: clamp(1.55rem, 3vw, 2.2rem);
            line-height: 1.1;
            margin: .25rem 0 .5rem;
        }
        .btc-hero-copy {
            color: #bac8d7;
            max-width: 760px;
            font-size: .9rem;
            line-height: 1.5;
        }
        .btc-chip-row { display:flex; flex-wrap:wrap; gap:.35rem; margin-top:.8rem; }
        .btc-chip {
            border: 1px solid #344b61;
            border-radius: 4px;
            padding: .2rem .42rem;
            color: #c7d5e4;
            font-size: .6rem;
            font-weight: 700;
            letter-spacing: .08em;
            text-transform: uppercase;
        }
        .btc-section-label { color: var(--btc-muted); margin: 1rem 0 .55rem; }
        .btc-module {
            min-height: 122px;
            height: 100%;
            padding: .85rem .9rem;
            background: var(--btc-panel);
            border: 1px solid var(--btc-line);
            border-radius: 7px;
        }
        .btc-module-top {
            display:flex;
            align-items:flex-start;
            justify-content:space-between;
            gap:.45rem;
            margin-bottom:.55rem;
        }
        .btc-module-name { color:var(--btc-text); font-weight:700; font-size:.88rem; }
        .btc-module-status {
            color:var(--btc-cyan);
            font-size:.58rem;
            font-weight:800;
            letter-spacing:.08em;
            text-transform:uppercase;
            white-space:normal;
            text-align:right;
        }
        .btc-module-status.ready { color:var(--btc-green); }
        .btc-module-status.build { color:var(--btc-amber); }
        .btc-module-desc { color:#9fb0c3; font-size:.74rem; line-height:1.45; }
        .btc-rule {
            background: var(--btc-panel);
            border: 1px solid var(--btc-line);
            border-left: 2px solid var(--btc-cyan);
            border-radius: 6px;
            padding: .72rem .85rem;
            color: #c3d0de;
            font-size: .78rem;
            line-height: 1.5;
            min-height: 76px;
        }
        .btc-footer {
            border-top: 1px solid var(--btc-line);
            margin-top: 1.5rem;
            padding-top: .7rem;
            color: #72849a;
            font-size: .64rem;
            letter-spacing: .04em;
        }
        @media (max-width: 900px) {
            .block-container { padding: 1rem 1.1rem 2rem; }
        }
        @media (max-width: 700px) {
            .block-container {
                padding: .75rem .7rem 1.5rem;
            }
            h1 { font-size: 1.5rem; }
            h2 { font-size: 1.12rem; }
            .btc-hero { padding: .9rem; margin-bottom: .7rem; }
            .btc-hero h1 { font-size: 1.5rem; }
            .btc-hero-copy { font-size: .82rem; }
            .btc-chip { font-size: .55rem; }
            .btc-module { min-height: 0; padding: .75rem; }
            .btc-rule { min-height: 0; }
            [data-testid="stMetric"] { padding: .58rem .62rem; }
            [data-testid="stMetricLabel"] p { font-size: .61rem; }
            [data-testid="stMetricValue"] { font-size: 1rem; }
            [data-testid="stPlotlyChart"] { overflow-x: auto; }
            [data-testid="stDataFrame"] { overflow-x: auto; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.sidebar:
        st.markdown(
            """
            <div class="btc-brand">
              <div class="btc-brand-mark">₿ / RESEARCH SYSTEM</div>
              <div class="btc-brand-name">BTC INTELLIGENCE TERMINAL</div>
              <div class="btc-brand-sub">Bitcoin · Markets · Network · Liquidity</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

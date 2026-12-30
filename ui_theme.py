"""Shared accessible display system for the BTC Intelligence Terminal.

Users can switch between a low-glare dark palette and a soft light palette.
The selected palette is applied consistently to Streamlit and Plotly charts.
"""
from copy import deepcopy

import plotly.io as pio
import streamlit as st


THEMES = {
    "Comfort dark": {
        "base": "plotly_dark",
        "bg": "#101720",
        "surface": "#182330",
        "surface_alt": "#202e3d",
        "line": "#344454",
        "text": "#e2e8ee",
        "muted": "#a7b4c2",
        "accent": "#82c7d0",
        "accent_soft": "#31535b",
        "positive": "#83c6a0",
        "warning": "#e0bd7c",
        "negative": "#df9292",
        "hero": "#1b2a38",
        "grid": "#2b3948",
        "colorway": ["#82c7d0", "#e0bd7c", "#91b9e3", "#a9c99d", "#c3a9dc", "#df9292"],
    },
    "Soft light": {
        "base": "plotly_white",
        "bg": "#f2f4f5",
        "surface": "#ffffff",
        "surface_alt": "#e9eef0",
        "line": "#d5dde1",
        "text": "#26343d",
        "muted": "#65747e",
        "accent": "#287d88",
        "accent_soft": "#dcebed",
        "positive": "#347b58",
        "warning": "#91651d",
        "negative": "#a44848",
        "hero": "#e7eef0",
        "grid": "#e1e6e9",
        "colorway": ["#287d88", "#b07a28", "#527eae", "#56865e", "#8666a5", "#b45c5c"],
    },
}


def apply_terminal_theme() -> None:
    """Apply the selected low-glare palette to Streamlit and Plotly."""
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
        appearance = st.selectbox(
            "Appearance",
            options=list(THEMES),
            index=0,
            key="btc_appearance",
            help="Comfort dark reduces glare. Soft light uses a muted, low-glare background.",
        )

    palette = THEMES[appearance]
    template = deepcopy(pio.templates[palette["base"]])
    template.layout.update(
        paper_bgcolor=palette["bg"],
        plot_bgcolor=palette["surface"],
        font=dict(color=palette["text"], family="Inter, Arial, sans-serif", size=13),
        title=dict(font=dict(color=palette["text"], size=16)),
        colorway=palette["colorway"],
        xaxis=dict(gridcolor=palette["grid"], zerolinecolor=palette["line"], linecolor=palette["line"]),
        yaxis=dict(gridcolor=palette["grid"], zerolinecolor=palette["line"], linecolor=palette["line"]),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=palette["muted"])),
        margin=dict(l=42, r=20, t=56, b=38),
        hoverlabel=dict(bgcolor=palette["surface"], bordercolor=palette["line"], font=dict(color=palette["text"])),
    )
    pio.templates["btc_terminal"] = template
    pio.templates.default = "btc_terminal"

    css = """
    <style>
    :root {
      color-scheme: __SCHEME__;
      --btc-bg: __BG__;
      --btc-panel: __SURFACE__;
      --btc-panel-soft: __SURFACE_ALT__;
      --btc-line: __LINE__;
      --btc-text: __TEXT__;
      --btc-muted: __MUTED__;
      --btc-accent: __ACCENT__;
      --btc-accent-soft: __ACCENT_SOFT__;
      --btc-positive: __POSITIVE__;
      --btc-warning: __WARNING__;
      --btc-negative: __NEGATIVE__;
      --btc-hero: __HERO__;
    }
    html, body, [data-testid="stAppViewContainer"] { background: var(--btc-bg); }
    .stApp { color: var(--btc-text); background: var(--btc-bg); }
    [data-testid="stHeader"] { background: var(--btc-bg); border-bottom: 1px solid var(--btc-line); }
    [data-testid="stToolbar"] { right: 1rem; }
    [data-testid="stSidebar"] { background: var(--btc-panel); border-right: 1px solid var(--btc-line); box-shadow: 8px 0 30px rgba(0,0,0,.08); }
    [data-testid="stSidebar"] > div:first-child { padding-top: .8rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--btc-muted); }
    [data-testid="stSidebar"] [data-testid="stPageLink"] a { border-radius: 8px; padding: .5rem .65rem; margin: .1rem 0; }
    [data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background: var(--btc-panel-soft); }\n    [data-testid="stSidebarNav"] { padding-top: .35rem; }\n    [data-testid="stSidebarNav"] a { border-radius: 8px; margin: .16rem .25rem; min-height: 2.55rem; }\n    [data-testid="stSidebarNav"] a[aria-current="page"] { background: var(--btc-accent-soft); border-left: 3px solid var(--btc-accent); font-weight: 750; }
    .block-container { max-width: 1540px; padding: 1.7rem 2.35rem 3rem; }
    h1, h2, h3 { color: var(--btc-text); letter-spacing: -.02em; line-height: 1.25; }
    h1 { font-size: clamp(1.65rem, 2.5vw, 2.15rem); font-weight: 680; margin-bottom: .4rem; }
    h2 { font-size: 1.32rem; font-weight: 650; margin-top: 1.35rem; }
    h3 { font-size: 1.05rem; font-weight: 630; margin-top: 1.05rem; }
    p, li, label { color: var(--btc-text); line-height: 1.58; }
    [data-testid="stCaptionContainer"] p { color: var(--btc-muted); font-size: .8rem; line-height: 1.5; }
    [data-testid="stMetric"] {
      min-width: 0; background: var(--btc-panel); border: 1px solid var(--btc-line);
      border-radius: 10px; padding: .82rem .95rem;
    }
    [data-testid="stMetricLabel"] p { color: var(--btc-muted); font-size: .72rem; letter-spacing: .045em; }
    [data-testid="stMetricValue"] { color: var(--btc-text); font-size: clamp(1.08rem, 1.8vw, 1.5rem); font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
    [data-testid="stMetricDelta"] { font-size: .78rem; }
    [data-testid="stAlert"] { border-radius: 9px; border: 1px solid var(--btc-line); }
    [data-testid="stMain"] { background: var(--btc-bg); }
    [data-testid="stMainBlockContainer"] { padding-top: 1.7rem; }
    [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] { min-width: 0; }
    [data-testid="stPlotlyChart"] iframe { border-radius: 11px; }
    [data-testid="stDataFrame"] { background: var(--btc-panel); }
    .stButton > button, .stDownloadButton > button {
      border: 1px solid var(--btc-line); border-radius: 8px; min-height: 2.55rem;
      font-weight: 650; transition: background .15s ease, border-color .15s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
      border-color: var(--btc-accent); color: var(--btc-accent);
    }
    [data-testid="stPageLink"] a {
      border: 1px solid var(--btc-line); border-radius: 8px; background: var(--btc-panel);
      min-height: 2.45rem; font-weight: 650; transition: border-color .15s ease, background .15s ease;
    }
    [data-testid="stPageLink"] a:hover { border-color: var(--btc-accent); background: var(--btc-accent-soft); }
    [data-testid="stRadio"] [role="radiogroup"] { gap: .35rem; }
    [data-testid="stRadio"] label {
      border: 1px solid var(--btc-line); border-radius: 7px; padding: .35rem .65rem;
      background: var(--btc-panel); margin: 0;
    }
    [data-testid="stRadio"] label:has(input:checked) {
      border-color: var(--btc-accent); background: var(--btc-accent-soft);
    }
    [data-testid="stSelectbox"] label, [data-testid="stRadio"] > label {
      color: var(--btc-muted); font-size: .76rem; font-weight: 700;
    }
    [data-testid="stExpander"] summary:hover { color: var(--btc-accent); }
    hr { border-color: var(--btc-line); opacity: .8; }
    
    [data-testid="stExpander"] { background: var(--btc-panel); border: 1px solid var(--btc-line); border-radius: 9px; }
    [data-testid="stExpander"] summary { min-height: 2.8rem; }
    [data-testid="stDataFrame"], [data-testid="stTable"] { max-width: 100%; border: 1px solid var(--btc-line); border-radius: 9px; overflow: hidden; }
    [data-baseweb="select"] > div, [data-baseweb="input"] > div, [data-baseweb="textarea"] > div {
      background: var(--btc-panel); border-color: var(--btc-line);
    }
    [data-testid="stPlotlyChart"] { width: 100%; min-width: 0; }
    button, [role="tab"] { touch-action: manipulation; }
    .btc-brand { padding: .15rem .2rem .85rem; border-bottom: 1px solid var(--btc-line); margin-bottom: .8rem; }
    .btc-brand-mark { color: var(--btc-accent); font-size: .67rem; font-weight: 800; letter-spacing: .15em; }
    .btc-brand-name { color: var(--btc-text); font-size: 1.02rem; font-weight: 760; letter-spacing: -.02em; margin-top: .25rem; }
    .btc-brand-sub { color: var(--btc-muted); font-size: .66rem; letter-spacing: .08em; margin-top: .22rem; }
    .btc-eyebrow, .btc-section-label { color: var(--btc-accent); font-size: .68rem; font-weight: 760; letter-spacing: .12em; }
    .btc-hero { background: linear-gradient(115deg, var(--btc-hero), var(--btc-panel)); border: 1px solid var(--btc-line); border-radius: 14px; padding: 1.65rem 1.8rem; margin: .1rem 0 1.35rem; box-shadow: 0 10px 32px rgba(0,0,0,.08); }
    .btc-hero h1 { font-size: clamp(1.7rem, 3vw, 2.25rem); line-height: 1.15; margin: .3rem 0 .55rem; }
    .btc-hero-copy { color: var(--btc-muted); max-width: 780px; font-size: .94rem; line-height: 1.62; }
    .btc-chip-row { display:flex; flex-wrap:wrap; gap:.42rem; margin-top:.9rem; }
    .btc-chip { border: 1px solid var(--btc-line); background: var(--btc-panel); border-radius: 6px; padding: .24rem .5rem; color: var(--btc-muted); font-size: .64rem; font-weight: 700; letter-spacing: .045em; }
    .btc-section-label { color: var(--btc-muted); margin: 1.15rem 0 .65rem; }
    .btc-module { min-height: 128px; height: 100%; padding: 1.05rem; background: var(--btc-panel); border: 1px solid var(--btc-line); border-radius: 11px; box-shadow: 0 5px 18px rgba(0,0,0,.045); transition: border-color .15s ease, transform .15s ease; }\n    .btc-module:hover { border-color: var(--btc-accent); transform: translateY(-2px); }
    .btc-module-top { display:flex; align-items:flex-start; justify-content:space-between; gap:.5rem; margin-bottom:.6rem; }
    .btc-module-name { color:var(--btc-text); font-weight:700; font-size:.91rem; }
    .btc-module-status { color:var(--btc-accent); font-size:.62rem; font-weight:780; letter-spacing:.055em; text-align:right; }
    .btc-module-status.ready { color:var(--btc-positive); }
    .btc-module-status.build { color:var(--btc-warning); }
    .btc-module-desc { color:var(--btc-muted); font-size:.79rem; line-height:1.55; }
    .btc-rule { background:var(--btc-panel); border:1px solid var(--btc-line); border-left:3px solid var(--btc-accent); border-radius:8px; padding:.82rem .95rem; color:var(--btc-text); font-size:.82rem; line-height:1.58; min-height:80px; }
    .btc-footer { border-top:1px solid var(--btc-line); margin-top:1.6rem; padding-top:.8rem; color:var(--btc-muted); font-size:.68rem; letter-spacing:.04em; }
    @media (max-width: 900px) { .block-container { padding: 1.1rem 1.15rem 2rem; } }
    @media (max-width: 700px) {
      .block-container { padding: .85rem .75rem 1.6rem; }
      h1 { font-size: 1.55rem; } h2 { font-size: 1.18rem; }
      .btc-hero { padding: 1rem; margin-bottom: .8rem; }
      .btc-hero h1 { font-size: 1.58rem; }
      .btc-hero-copy { font-size: .86rem; }
      .btc-chip { font-size: .59rem; }
      .btc-module { min-height: 0; padding: .82rem; }
      .btc-rule { min-height: 0; }
      [data-testid="stMetric"] { padding: .65rem .68rem; }
      [data-testid="stMetricLabel"] p { font-size: .65rem; }
      [data-testid="stMetricValue"] { font-size: 1.02rem; }
      [data-testid="stPlotlyChart"] { overflow-x: auto; }
      [data-testid="stDataFrame"] { overflow-x: auto; }
    }
    @media (prefers-reduced-motion: reduce) { *, *::before, *::after { scroll-behavior: auto !important; transition: none !important; } }
    </style>
    """
    tokens = {
        "__SCHEME__": "dark" if appearance == "Comfort dark" else "light",
        "__BG__": palette["bg"], "__SURFACE__": palette["surface"],
        "__SURFACE_ALT__": palette["surface_alt"], "__LINE__": palette["line"],
        "__TEXT__": palette["text"], "__MUTED__": palette["muted"],
        "__ACCENT__": palette["accent"], "__ACCENT_SOFT__": palette["accent_soft"],
        "__POSITIVE__": palette["positive"], "__WARNING__": palette["warning"],
        "__NEGATIVE__": palette["negative"], "__HERO__": palette["hero"],
    }
    for token, value in tokens.items():
        css = css.replace(token, value)
    st.markdown(css, unsafe_allow_html=True)

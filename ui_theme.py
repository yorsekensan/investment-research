"""Shared visual system for the BTC Intelligence research terminal."""
import streamlit as st


def apply_terminal_theme() -> None:
    """Apply a restrained institutional dark theme across every Streamlit page."""
    st.markdown(
        """
        <style>
        :root {
            --btc-bg: #0b1018;
            --btc-panel: #111a27;
            --btc-panel-2: #152132;
            --btc-line: #26364a;
            --btc-text: #e7edf5;
            --btc-muted: #8fa1b7;
            --btc-amber: #e6ad55;
            --btc-cyan: #62c4d7;
            --btc-green: #62c99a;
        }

        .stApp {
            background:
                radial-gradient(ellipse at 78% -12%, rgba(36, 83, 112, .20), transparent 38%),
                linear-gradient(180deg, #0b1018 0%, #0d1420 100%);
            color: var(--btc-text);
        }
        [data-testid="stHeader"] {
            background: rgba(11, 16, 24, .82);
            border-bottom: 1px solid rgba(72, 96, 124, .18);
        }
        [data-testid="stToolbar"] { right: 1rem; }
        [data-testid="stSidebar"] {
            background: #0a111b;
            border-right: 1px solid var(--btc-line);
        }
        [data-testid="stSidebar"] > div:first-child { padding-top: 1.1rem; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: var(--btc-muted);
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a {
            border-radius: 7px;
            padding: .48rem .65rem;
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
            background: #172538;
        }
        .block-container {
            max-width: 1500px;
            padding-top: 2.1rem;
            padding-bottom: 3rem;
        }
        h1, h2, h3 { letter-spacing: -.035em; color: var(--btc-text); }
        h1 { font-weight: 650; }
        h2 { font-weight: 620; }
        h3 { font-weight: 600; }
        p, li { color: #c2cedc; }
        [data-testid="stCaptionContainer"] p {
            color: var(--btc-muted);
            font-size: .78rem;
        }
        [data-testid="stMetric"] {
            background: linear-gradient(145deg, #142132, #101925);
            border: 1px solid var(--btc-line);
            border-radius: 9px;
            padding: .9rem 1rem;
        }
        [data-testid="stMetricLabel"] p {
            color: var(--btc-muted);
            font-size: .76rem;
            text-transform: uppercase;
            letter-spacing: .08em;
        }
        [data-testid="stMetricValue"] {
            color: var(--btc-text);
            font-variant-numeric: tabular-nums;
        }
        [data-testid="stAlert"] { border-radius: 8px; }
        [data-testid="stExpander"] {
            border: 1px solid var(--btc-line);
            border-radius: 8px;
            background: rgba(17, 26, 39, .58);
        }
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            border: 1px solid var(--btc-line);
            border-radius: 8px;
            overflow: hidden;
        }
        [data-baseweb="select"] > div, [data-baseweb="input"] > div,
        [data-baseweb="textarea"] > div {
            background: #111a27;
            border-color: var(--btc-line);
        }
        .btc-brand {
            padding: .2rem .25rem 1.1rem;
            border-bottom: 1px solid var(--btc-line);
            margin-bottom: 1rem;
        }
        .btc-brand-mark {
            color: var(--btc-amber);
            font-size: .72rem;
            font-weight: 800;
            letter-spacing: .18em;
        }
        .btc-brand-name {
            color: #edf3fa;
            font-size: 1.08rem;
            font-weight: 700;
            letter-spacing: -.035em;
            margin-top: .25rem;
        }
        .btc-brand-sub {
            color: var(--btc-muted);
            font-size: .68rem;
            letter-spacing: .12em;
            text-transform: uppercase;
            margin-top: .25rem;
        }
        .btc-eyebrow {
            color: var(--btc-cyan);
            font-size: .7rem;
            font-weight: 750;
            letter-spacing: .16em;
            text-transform: uppercase;
            margin-bottom: .45rem;
        }
        .btc-hero {
            background:
                radial-gradient(circle at 88% 20%, rgba(98,196,215,.13), transparent 28%),
                linear-gradient(120deg, #17283a 0%, #111b29 58%, #111925 100%);
            border: 1px solid #2a4055;
            border-radius: 13px;
            padding: 1.45rem 1.6rem;
            margin: .25rem 0 1.15rem;
        }
        .btc-hero h1 {
            font-size: clamp(1.65rem, 3vw, 2.35rem);
            line-height: 1.08;
            margin: 0 0 .65rem;
        }
        .btc-hero-copy {
            color: #b6c5d6;
            max-width: 760px;
            font-size: .94rem;
            line-height: 1.6;
        }
        .btc-chip-row { display:flex; flex-wrap:wrap; gap:.45rem; margin-top:1.05rem; }
        .btc-chip {
            border: 1px solid #344b61;
            border-radius: 5px;
            padding: .25rem .5rem;
            color: #c7d5e4;
            font-size: .65rem;
            font-weight: 700;
            letter-spacing: .1em;
            text-transform: uppercase;
        }
        .btc-section-label {
            color: var(--btc-muted);
            font-size: .68rem;
            font-weight: 750;
            letter-spacing: .15em;
            text-transform: uppercase;
            margin: 1.3rem 0 .65rem;
        }
        .btc-module {
            min-height: 148px;
            height: 100%;
            padding: 1rem 1.05rem;
            background: linear-gradient(150deg, #142132, #101925);
            border: 1px solid var(--btc-line);
            border-radius: 9px;
        }
        .btc-module-top {
            display:flex;
            align-items:center;
            justify-content:space-between;
            gap:.5rem;
            margin-bottom:.75rem;
        }
        .btc-module-name { color:#e7edf5; font-weight:700; font-size:.94rem; }
        .btc-module-status {
            color: var(--btc-cyan);
            font-size: .61rem;
            font-weight: 800;
            letter-spacing: .1em;
            text-transform: uppercase;
            white-space: nowrap;
        }
        .btc-module-status.ready { color: var(--btc-green); }
        .btc-module-status.build { color: var(--btc-amber); }
        .btc-module-desc { color:#9fb0c3; font-size:.78rem; line-height:1.5; }
        .btc-rule {
            background: #111b28;
            border: 1px solid var(--btc-line);
            border-left: 3px solid var(--btc-cyan);
            border-radius: 7px;
            padding: .85rem 1rem;
            color: #c3d0de;
            font-size: .82rem;
            line-height: 1.55;
            min-height: 86px;
        }
        .btc-footer {
            border-top: 1px solid var(--btc-line);
            margin-top: 1.8rem;
            padding-top: .8rem;
            color: #72849a;
            font-size: .68rem;
            letter-spacing: .04em;
        }
        /* Keep research charts and dense data usable on narrow screens. */
        [data-testid="stPlotlyChart"] { width: 100%; min-width: 0; }
        [data-testid="stDataFrame"] { max-width: 100%; }
        [data-testid="stMetric"] { min-width: 0; }
        [data-testid="stMetricValue"] { overflow-wrap: anywhere; }
        [data-testid="stExpander"] summary { min-height: 2.75rem; }
        button, [role="tab"] { touch-action: manipulation; }
        @media (max-width: 700px) {
            .block-container {
                padding-top: .9rem;
                padding-left: .75rem;
                padding-right: .75rem;
                padding-bottom: 2rem;
            }
            .btc-hero { padding: 1rem; margin-bottom: .8rem; }
            .btc-hero h1 { font-size: 1.55rem; }
            .btc-hero-copy { font-size: .86rem; line-height: 1.5; }
            .btc-chip-row { gap: .35rem; margin-top: .8rem; }
            .btc-chip { font-size: .58rem; padding: .22rem .4rem; }
            .btc-module { min-height: 0; padding: .85rem; }
            .btc-rule { min-height: 0; }
            [data-testid="stMetric"] { padding: .65rem .7rem; }
            [data-testid="stMetricLabel"] p { font-size: .66rem; }
            [data-testid="stMetricValue"] { font-size: 1.15rem; }
            [data-testid="stPlotlyChart"], [data-testid="stDataFrame"] { overflow-x: auto; }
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
              <div class="btc-brand-name">INTELLIGENCE TERMINAL</div>
              <div class="btc-brand-sub">Bitcoin · Evidence · Context</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

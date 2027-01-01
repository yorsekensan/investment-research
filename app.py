import streamlit as st

from ui_theme import apply_terminal_theme

st.set_page_config(
    page_title="BTC Intelligence Terminal",
    page_icon="🟠",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_terminal_theme()

overview = st.Page("pages/home.py", title="Overview", icon="📊", default=True)
technical = st.Page("pages/technical.py", title="Technical", icon="📈")
etf = st.Page("pages/etf.py", title="ETF Flows", icon="🏦")
onchain = st.Page("pages/onchain.py", title="On-chain", icon="🔗")
mining = st.Page("pages/mining.py", title="Mining", icon="⛏️")
macro = st.Page("pages/macro.py", title="Macro & Liquidity", icon="🌐")
backtest = st.Page("pages/backtest.py", title="Halving Cycle & Backtest", icon="🧪")

# Flat navigation is predictable across Streamlit versions and screen sizes.
navigation = st.navigation(
    [overview, technical, etf, onchain, mining, macro, backtest],
    position="sidebar",
)
navigation.run()

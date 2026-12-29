import streamlit as st

st.title("₿ BTC Intelligence")
st.caption("Bicara berdasarkan data, fakta, dan angka.")

st.info(
    "Foundation build — data integrations are not active yet. "
    "No live price, score, or market regime is displayed until its source and validation are implemented."
)

st.subheader("Research coverage")
cols = st.columns(3)
modules = [
    ("Technical", "MA / EMA / Stochastic RSI", "Indicator definitions are being established."),
    ("ETF flows", "Institutional demand", "Provider and historical coverage are being evaluated."),
    ("On-chain", "Valuation and network behaviour", "Free access and metric definitions require validation."),
    ("Mining", "Network security and miner economics", "Metrics and calculation inputs are being assessed."),
    ("Macro", "Liquidity and cross-asset context", "Series selection and update cadence are being documented."),
    ("Research", "Evidence-led interpretation", "Research framework is being established."),
]
for i, (name, scope, status) in enumerate(modules):
    with cols[i % 3]:
        st.markdown(f"### {name}")
        st.write(scope)
        st.caption(status)

st.divider()
st.subheader("Data quality rules")
st.markdown(
    "- Every observation must identify its provider, observation time, retrieval time, and unit.\n"
    "- Delayed or stale data must be labelled; it must never be presented as live.\n"
    "- Missing values remain missing. No fabricated fallbacks or silent proxy substitutions.\n"
    "- Raw facts, calculated indicators, interpretations, and hypotheses remain separate."
)
st.caption("Current build status: application foundation only. No investment signal is generated.")

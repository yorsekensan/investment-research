import streamlit as st

st.title("Macro & Liquidity")
st.caption("Macro conditions and cross-asset context relevant to Bitcoin.")
st.warning("Macro providers are not connected. No current macro readings or regime labels are generated.")
st.markdown("""
**Candidate series**
- US Dollar Index (DXY)
- US Treasury yields
- Federal Reserve balance sheet and selected liquidity series
- S&P 500 as cross-asset risk context

Each series needs an explicit provider, series identifier, observation frequency, release lag, unit, and transformation. Correlation is not causation; macro relationships are contextual rather than deterministic signals.
""")

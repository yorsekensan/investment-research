import streamlit as st

st.title("On-chain Valuation & Behaviour")
st.caption("Network-derived valuation and holder behaviour.")
st.warning("No on-chain provider is connected. All metrics are currently unavailable.")
st.markdown("""
**Candidate metrics**
- MVRV and MVRV Z-Score
- Realized Price and NUPL
- SOPR / aSOPR
- Exchange reserves and netflows
- Long-term / short-term holder supply

A metric will only be enabled after its definition, source coverage, licensing, update frequency, and reproducibility are verified. A free endpoint is not assumed to include paid-tier metrics.
""")

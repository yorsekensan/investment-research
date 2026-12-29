import streamlit as st

st.title("Spot Bitcoin ETF Flows")
st.caption("Institutional demand and fund-level positioning.")
st.warning("ETF data integration is not active. No flow values are displayed.")
st.markdown("""
**Planned coverage**
- Daily net creations/redemptions and cumulative net flows
- Net assets / AUM and BTC holdings where consistently available
- Flow versus BTC price, with timezone and publication-lag awareness

**Validation requirements**
- Identify the reporting date separately from retrieval time.
- Preserve provider revisions and null values.
- Cross-check material observations where possible.
- Do not treat trading volume as net inflow.
""")

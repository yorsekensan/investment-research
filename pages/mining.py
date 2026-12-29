import streamlit as st

st.title("Mining Economics")
st.caption("Bitcoin network security, miner revenue, and economic pressure.")
st.warning("Mining data integration is not active. No live network or profitability readings are shown.")
st.markdown("""
**Candidate metrics**
- Network hashrate and difficulty
- Hashprice and miner revenue
- Puell Multiple
- Miner reserves / net position, where a defensible source exists
- Transaction fees and fee share of miner revenue

Network estimates and miner financial metrics are different data classes. Estimated hashrate must not be presented as a directly observed value.
""")

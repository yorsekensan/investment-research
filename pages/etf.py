"""US spot BTC ETF page — intentionally disabled pending provider rights clarification.

The adapter and its tests are retained in this draft PR for future activation only.
No API key is read, no provider request is made, and no SoSoValue data is displayed.
"""
import streamlit as st

st.title("US Spot Bitcoin ETF Flows")
st.caption("ETF flow research is not currently active.")

st.warning(
    "SoSoValue ETF data integration is intentionally disabled pending written "
    "clarification of permitted use from the provider."
)
st.info(
    "No API calls, data ingestion, caching, dashboard display, exports, or "
    "downstream exposure are enabled. Configuring an API key will not activate "
    "this module."
)
st.caption(
    "The adapter implementation is retained for technical testing only. "
    "Activation requires documented provider permission covering this platform's "
    "purpose, audience, storage, display, derived metrics, and any downstream use."
)

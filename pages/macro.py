"""Macro and liquidity context using individually sourced FRED series."""
import os

import plotly.express as px
import streamlit as st

from data_providers.fred import FREDDataError, SERIES, fetch_macro_series

st.title("Macro & Liquidity")
st.caption("US macro context for Bitcoin research. Series are displayed independently; no composite regime score.")

api_key = st.secrets.get("FRED_API_KEY", "") or os.getenv("FRED_API_KEY", "")
private_ack = str(st.secrets.get("FRED_PRIVATE_USE_ACK", "") or os.getenv("FRED_PRIVATE_USE_ACK", "")).lower() == "true"
private_access = str(st.secrets.get("FRED_PRIVATE_APP_ACCESS_CONFIRMED", "") or os.getenv("FRED_PRIVATE_APP_ACCESS_CONFIRMED", "")).lower() == "true"

if not api_key:
    st.info("Macro data is not configured. Add a free FRED API key as FRED_API_KEY in Streamlit Secrets.")
elif not (private_ack and private_access):
    st.warning(
        "Macro data is gated until personal/non-commercial use and private app access are confirmed. "
        "FRED terms restrict general reuse of content and third-party series may carry separate copyright. "
        "Do not set the access confirmation until the deployed app is restricted to approved users."
    )
else:
    st.markdown(
        "Source: [Federal Reserve Economic Data (FRED)](https://fred.stlouisfed.org/) · "
        "[FRED API Terms](https://fred.stlouisfed.org/docs/api/terms_of_use.html). "
        "This product uses the FRED API but is not endorsed or certified by the Federal Reserve Bank of St. Louis."
    )
    try:
        with st.spinner("Loading macro series and checking provider metadata..."):
            series_list = fetch_macro_series(api_key)
        for item in series_list:
            st.subheader(item.label)
            latest = item.data.iloc[-1]
            col1, col2, col3 = st.columns(3)
            col1.metric("Latest", f"{latest['value']:,.2f} {item.display_unit}")
            col2.metric("Observation date", f"{latest['date']:%Y-%m-%d}")
            col3.metric("Frequency", item.frequency)
            st.caption(f"{item.description} · Series ID: {item.series_id} · Retrieved: {item.retrieved_at:%Y-%m-%d %H:%M UTC}")
            chart = px.line(item.data, x="date", y="value", title=item.label, labels={"date": "Observation date (UTC)", "value": item.display_unit})
            chart.update_layout(height=280, margin=dict(l=12, r=12, t=48, b=12), autosize=True)
            st.plotly_chart(chart, use_container_width=True, config={"responsive": True, "displayModeBar": False})
            with st.expander(f"Latest {item.series_id} observations"):
                st.dataframe(item.data.tail(20), use_container_width=True, hide_index=True)
        st.caption("No forward-fill, zero-fill or synthetic composite score. FRED observations may be revised; observation date is not retrieval date.")
    except FREDDataError as exc:
        st.error(f"Macro data could not be loaded safely: {exc}")
        st.info("No proxy values are substituted. Check the API key, provider response and series-use restrictions.")

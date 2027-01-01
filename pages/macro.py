"""Macro and liquidity context using independently sourced FRED series."""
import os

import plotly.express as px
import streamlit as st

from data_providers.fred import FREDDataError, fetch_macro_series

st.title("Macro & Liquidity")
st.caption("US macro context for Bitcoin research. Series are displayed independently; no composite regime score.")

api_key = st.secrets.get("FRED_API_KEY", "") or os.getenv("FRED_API_KEY", "")
if not api_key:
    st.warning("FRED API key is not configured.")
    st.markdown(
        "Add a free API key directly to Streamlit Secrets as `FRED_API_KEY`. "
        "Do not paste the key into chat or commit it to GitHub."
    )
    st.link_button("Get a FRED API key", "https://fred.stlouisfed.org/docs/api/api_key.html")
else:
    if st.button("Refresh macro data", key="refresh_macro_data"):
        st.cache_data.clear()

    @st.cache_data(ttl=21600, show_spinner=False)
    def load_macro_snapshot(key: str):
        return fetch_macro_series(key)

    st.markdown(
        "Source: [Federal Reserve Economic Data (FRED)](https://fred.stlouisfed.org/) · "
        "[API terms](https://fred.stlouisfed.org/docs/api/terms_of_use.html). "
        "Series carrying third-party copyright notes are excluded by the data adapter. "
        "FRED is not affiliated with or endorsing this research terminal."
    )
    try:
        with st.spinner("Loading macro series and checking series metadata..."):
            series_list = load_macro_snapshot(api_key)
        if not series_list:
            st.warning("FRED returned no eligible macro series.")
        for item in series_list:
            st.subheader(item.label)
            latest = item.data.iloc[-1]
            col1, col2, col3 = st.columns(3)
            col1.metric("Latest", f"{latest['value']:,.2f} {item.display_unit}")
            col2.metric("Observation date", f"{latest['date']:%Y-%m-%d}")
            col3.metric("Frequency", item.frequency)
            st.caption(
                f"{item.description} · Series ID: {item.series_id} · "
                f"Retrieved: {item.retrieved_at:%Y-%m-%d %H:%M UTC}"
            )
            chart = px.line(
                item.data,
                x="date",
                y="value",
                title=item.label,
                labels={"date": "Observation date (UTC)", "value": item.display_unit},
            )
            chart.update_layout(height=280, margin=dict(l=12, r=12, t=48, b=12), autosize=True)
            st.plotly_chart(chart, use_container_width=True, config={"responsive": True, "displayModeBar": False})
            with st.expander(f"Latest {item.series_id} observations"):
                st.dataframe(item.data.tail(20), use_container_width=True, hide_index=True)
        st.caption(
            "WALCL and WRESBAL are shown in USD trillions; DGS10 in percent; "
            "DTWEXBGS as an index. Observation date is not retrieval date. "
            "No forward-fill, zero-fill or synthetic liquidity score is used."
        )
    except FREDDataError as exc:
        st.error(f"Macro data could not be loaded: {exc}")
        st.info("Check that the FRED key is valid and that the selected series remain available.")

import pandas as pd
import plotly.express as px
import streamlit as st

from data_providers.coinmetrics_community import (
    CoinMetricsDataError,
    SUPPORTED_BTC_METRICS,
    fetch_btc_network_metrics,
)
from data_providers.freshness import format_observation_age


st.title("On-chain Activity")
st.caption("Daily Bitcoin network activity observations. Address activity is not equivalent to unique people or investment demand.")


@st.cache_data(ttl=21600, show_spinner=False)
def load_network_snapshot():
    return fetch_btc_network_metrics(metrics=("AdrActCnt",), limit=730)


try:
    with st.spinner("Fetching verified daily BTC activity metrics..."):
        snapshot = load_network_snapshot()
    data = snapshot.data.copy()
    valid = data.dropna(subset=["AdrActCnt"]).copy()
    latest_valid_at = (
        valid["time"].iloc[-1].to_pydatetime() if not valid.empty
        else snapshot.latest_observation_at
    )
    st.caption(
        f"Source: **{snapshot.source}** · Asset: **BTC** · Frequency: **Daily** · "
        f"Retrieved: {snapshot.retrieved_at:%Y-%m-%d %H:%M UTC}"
    )
    st.caption(
        f"Latest non-null provider observation: **{latest_valid_at:%Y-%m-%d %H:%M UTC}** · "
        f"Observation age: **{format_observation_age(latest_valid_at)}**."
    )
    st.markdown(
        "Source: Coin Metrics Community API · "
        "[Community data terms and scope](https://github.com/coinmetrics/product-docs/blob/master/docs/packages/coin-metrics-community-data.md)."
    )
    if valid.empty:
        st.warning("No valid daily active-address observations are currently available.")
    else:
        latest = valid.iloc[-1]
        left, middle = st.columns(2)
        left.metric("Active Addresses", f"{latest['AdrActCnt']:,.0f}")
        middle.metric("Valid daily points", f"{len(valid):,}")
        fig = px.line(
            valid, x="time", y="AdrActCnt",
            title="Daily active addresses",
            labels={"time": "Observation date (UTC)", "AdrActCnt": "Addresses/day"},
        )
        fig.update_layout(height=360, margin=dict(l=12, r=12, t=52, b=16), autosize=True)
        st.plotly_chart(fig, use_container_width=True, config={"responsive": True, "displayModeBar": False})
    with st.expander("Metric definition and interpretation", expanded=False):
        st.markdown(
            f"**Active Addresses (AdrActCnt)**\n\n{SUPPORTED_BTC_METRICS['AdrActCnt']['description']}\n\n"
            "- What it measures: daily network address activity, not unique users, wallets, or investor demand.\n"
            "- How to read it: sustained changes can indicate changes in on-chain activity; interpret alongside transaction count, fees, exchange flows, and market conditions.\n"
            "- Thresholds: no universal bullish/bearish cutoff. Compare with its own history and account for batching, change addresses, and protocol-level effects."
        )
    st.info(
        "Hash rate is presented separately under Mining. MVRV, Realized Price, NUPL, SOPR, "
        "exchange reserves and holder cohorts remain unavailable until free access and usage rights are independently confirmed."
    )
    with st.expander("Latest daily observations", expanded=False):
        st.dataframe(valid.tail(30), use_container_width=True, hide_index=True)
except CoinMetricsDataError as exc:
    st.error(f"BTC on-chain data is currently unavailable: {exc}")
    st.info("No substitute or paid-tier data is displayed. Try again later; source and methodology remain documented.")
except (ValueError, KeyError, TypeError) as exc:
    st.error(f"Unable to render on-chain data safely: {exc}")

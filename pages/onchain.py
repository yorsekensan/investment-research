import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from data_providers.coinmetrics_community import (
    CoinMetricsDataError,
    SUPPORTED_BTC_METRICS,
    fetch_btc_network_metrics,
)


st.title("On-chain Valuation & Network Activity")
st.caption("Daily Bitcoin network observations. Network activity is not equivalent to user count or investment demand.")


@st.cache_data(ttl=21600, show_spinner=False)
def load_network_snapshot():
    return fetch_btc_network_metrics(metrics=("AdrActCnt", "HashRate"), limit=730)


try:
    with st.spinner("Fetching verified daily BTC network metrics..."):
        snapshot = load_network_snapshot()

    data = snapshot.data.copy()
    latest = data.iloc[-1]
    st.caption(
        f"Source: **{snapshot.source}** · Asset: **BTC** · Frequency: **Daily** · "
        f"Retrieved: {snapshot.retrieved_at:%Y-%m-%d %H:%M UTC}"
    )
    st.caption(
        f"Latest provider observation: **{snapshot.latest_observation_at:%Y-%m-%d %H:%M UTC}**. "
        "Observation time and retrieval time are different; the newest daily point may be delayed or revised."
    )
    st.markdown(
        "Source: Coin Metrics Community API · Community dataset under its "
        "[Creative Commons terms](https://github.com/coinmetrics/product-docs/blob/master/docs/packages/coin-metrics-community-data.md). "
        "Community access is limited and rate-limited; no API key is required for community endpoints."
    )

    def metric_text(value, suffix=""):
        if pd.isna(value):
            return "Unavailable"
        return f"{value:,.2f}{suffix}"

    col1, col2 = st.columns(2)
    col1.metric("Active Addresses", metric_text(latest["AdrActCnt"]))
    col2.metric("Mean Hash Rate", metric_text(latest["HashRate"] / 1e18, " EH/s"))

    chart_data = data.assign(HashRate_EH_s=data["HashRate"] / 1e18)
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.12,
        subplot_titles=("Active Addresses · daily", "Mean Hash Rate · EH/s"),
    )
    fig.add_trace(
        go.Scatter(x=chart_data["time"], y=chart_data["AdrActCnt"], mode="lines", name="Active Addresses"),
        row=1, col=1,
    )
    fig.add_trace(
        go.Scatter(x=chart_data["time"], y=chart_data["HashRate_EH_s"], mode="lines", name="Mean Hash Rate"),
        row=2, col=1,
    )
    fig.update_yaxes(title_text="Addresses/day", row=1, col=1)
    fig.update_yaxes(title_text="EH/s", row=2, col=1)
    fig.update_layout(height=650, legend_orientation="h", margin=dict(l=20, r=20, t=70, b=20))
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Metric definitions and interpretation"):
        st.markdown(
            "**Active Addresses (AdrActCnt)**\n\n"
            f"{SUPPORTED_BTC_METRICS['AdrActCnt']['description']}\n\n"
            "- What it measures: daily network address activity, not unique users, wallets, or investor demand.\n"
            "- How to read it: sustained changes can indicate changes in on-chain activity; interpret alongside transaction count, fees, exchange flows, and market conditions.\n"
            "- Thresholds: no universal bullish/bearish cutoff. Compare with its own history and account for batching, change addresses, and protocol-level effects.\n\n"
            "**Mean Hash Rate (HashRate)**\n\n"
            f"{SUPPORTED_BTC_METRICS['HashRate']['description']}\n\n"
            "- What it measures: estimated computational work rate securing the Bitcoin network.\n"
            "- How to read it: trend and volatility provide mining/network context; short-term changes can reflect difficulty-cycle dynamics and miner economics.\n"
            "- Thresholds: no universal bullish/bearish level. Do not interpret rising hash rate as a direct buy signal or proof of miner profitability.\n\n"
            "**Data limitations**\n\n"
            "- Both series are daily observations from Coin Metrics Community coverage; the free dataset is a subset of paid coverage.\n"
            "- Missing provider values remain unavailable; no forward-fill or synthetic readings.\n"
            "- This page does not yet provide MVRV, MVRV Z-Score, Realized Price, NUPL, SOPR, exchange reserves, or holder cohort metrics. Those remain unavailable until free access and usage rights are independently confirmed."
        )

    with st.expander("Latest daily observations"):
        st.dataframe(data.tail(30), use_container_width=True, hide_index=True)

except CoinMetricsDataError as exc:
    st.error(f"BTC network data is currently unavailable: {exc}")
    st.info("No substitute or paid-tier data is displayed. Try again later; the source and methodology remain documented.")
except (ValueError, KeyError) as exc:
    st.error(f"Unable to render on-chain data safely: {exc}")

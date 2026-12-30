"""Bitcoin mining and network-security metrics."""
import pandas as pd
import plotly.express as px
import streamlit as st

from data_providers.coinmetrics_community import (
    CoinMetricsDataError,
    SUPPORTED_BTC_METRICS,
    fetch_btc_network_metrics,
)
from data_providers.freshness import format_observation_age


st.title("Mining Economics")
st.caption("Network hash rate, protocol difficulty and miner economics — with estimated and unavailable data kept distinct.")


@st.cache_data(ttl=21600, show_spinner=False)
def load_hashrate_snapshot():
    return fetch_btc_network_metrics(metrics=("HashRate",), limit=365)


if st.button("Refresh mining data", key="refresh_mining_data"):
    load_hashrate_snapshot.clear()

try:
    with st.spinner("Fetching verified daily BTC hashrate observations..."):
        snapshot = load_hashrate_snapshot()
    data = snapshot.data.copy()
    valid = data.dropna(subset=["HashRate"]).copy()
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
        f"Observation age: **{format_observation_age(latest_valid_at)}**. "
        "Observation time and retrieval time are different."
    )
    st.markdown(
        "Source: Coin Metrics Community API · "
        "[Community data terms and scope](https://github.com/coinmetrics/product-docs/blob/master/docs/packages/coin-metrics-community-data.md). "
        "No API key is required for this Community metric."
    )
    if valid.empty:
        st.warning("No valid daily BTC hashrate observations are currently available.")
    else:
        valid["HashRate_EH_s"] = valid["HashRate"] / 1e18
        latest = valid.iloc[-1]
        left, middle, right = st.columns(3)
        left.metric("Mean network hashrate", f"{latest['HashRate_EH_s']:,.2f} EH/s")
        middle.metric("Latest observation", f"{latest['time']:%Y-%m-%d}")
        right.metric("Valid daily points", f"{len(valid):,}")
        fig = px.line(
            valid, x="time", y="HashRate_EH_s",
            title="Estimated Bitcoin network hashrate",
            labels={"time": "Observation date (UTC)", "HashRate_EH_s": "Mean hashrate (EH/s)"},
        )
        fig.update_layout(height=360, margin=dict(l=12, r=12, t=52, b=16), autosize=True)
        st.plotly_chart(fig, use_container_width=True, config={"responsive": True, "displayModeBar": False})

    with st.expander("Metric definition and interpretation", expanded=False):
        st.markdown(
            f"**Mean Hash Rate (HashRate)**\n\n{SUPPORTED_BTC_METRICS['HashRate']['description']}\n\n"
            "- What it measures: an estimate of the network's average computational work rate over the daily interval. It is not a direct reading from every miner's hardware.\n"
            "- How to read it: use the trend over weeks and months as network-security and mining-activity context. Short windows are noisy because block discovery is probabilistic.\n"
            "- What it does not tell us: hash rate alone does not reveal miner profit, electricity cost, fleet efficiency, debt, hedging or cash-flow pressure. It is not a buy/sell signal.\n"
            "- Thresholds: no universal bullish/bearish cutoff; compare with its own history and difficulty changes."
        )
    st.subheader("Metrics not yet available")
    st.info(
        "**Network difficulty / next adjustment:** not integrated. Coin Metrics' current coverage catalogue "
        "lists BTC DiffMean as Pro coverage rather than Community coverage. "
        "[Check current metric coverage](https://coverage.coinmetrics.io/asset-metrics/DiffMean)."
    )
    st.info(
        "**Hashprice, miner revenue, Puell Multiple and miner reserves:** unavailable in this release. "
        "We will not infer profitability from hashrate or combine unrelated estimates into a synthetic score."
    )
    with st.expander("Source-selection notes"):
        st.markdown(
            "- Coin Metrics Community HashRate is used because the existing adapter already verifies BTC daily coverage.\n"
            "- Coin Metrics DiffMean is not included in the Community coverage listing at review time; the paid tier is not used.\n"
            "- Mempool.space documents public hashrate and difficulty-adjustment endpoints, but its REST documentation warns about rate limits and does not itself grant a clear data-retention/reuse licence. We are not archiving those responses without explicit permission.\n"
            "- Blockchain.com exposes historical difficulty data, but its API terms restrict copying, storage and caching except within the agreement's permitted use. It is not selected as an archival source."
        )
    with st.expander("Latest daily observations", expanded=False):
        st.dataframe(valid.tail(30), use_container_width=True, hide_index=True)
except CoinMetricsDataError as exc:
    st.error(f"BTC mining data is currently unavailable: {exc}")
    st.info("The adapter is configured for Coin Metrics Community BTC HashRate (daily). No substitute or paid-tier data is displayed. Use Refresh mining data to retry after a transient provider error.")
    st.caption("If the error persists, the exact provider response above is the diagnostic needed to distinguish outage, coverage or schema changes.")
except (ValueError, KeyError, TypeError) as exc:
    st.error(f"Unable to render mining data safely: {exc}")

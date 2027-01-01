"""Bitcoin mining and network-security metrics."""
import plotly.express as px
import streamlit as st

from data_providers.freshness import format_observation_age
from data_providers.mempool_mining import (
    MempoolMiningError,
    WINDOWS,
    fetch_mining_snapshot,
)

st.title("Mining Economics")
st.caption("Bitcoin network hashrate and protocol difficulty. Network estimates are distinct from miner profitability.")

window = st.selectbox(
    "History window",
    WINDOWS,
    index=3,
    format_func=lambda value: {"1m": "1 month", "3m": "3 months", "6m": "6 months", "1y": "1 year", "2y": "2 years", "3y": "3 years"}[value],
    key="mining_history_window",
)
if st.button("Refresh mining data", key="refresh_mining_data"):
    st.cache_data.clear()

@st.cache_data(ttl=1800, show_spinner=False)
def load_mining_snapshot(selected_window: str):
    return fetch_mining_snapshot(window=selected_window)

try:
    with st.spinner("Loading Bitcoin network mining history..."):
        snapshot = load_mining_snapshot(window)
    data = snapshot.data.copy()
    latest = data.iloc[-1]
    latest_at = latest["time"].to_pydatetime()

    st.caption(
        f"Source: **{snapshot.source}** · Asset: **BTC** · "
        f"Retrieved: **{snapshot.retrieved_at:%Y-%m-%d %H:%M UTC}**"
    )
    st.caption(
        f"Latest historical hashrate observation: **{latest_at:%Y-%m-%d %H:%M UTC}** · "
        f"Observation age: **{format_observation_age(latest_at)}**."
    )

    current_hashrate = snapshot.current_hashrate_hs
    current_difficulty = snapshot.current_difficulty
    left, middle, right = st.columns(3)
    left.metric(
        "Current network hashrate",
        f"{current_hashrate / 1e18:,.2f} EH/s" if current_hashrate is not None else "Unavailable",
    )
    middle.metric(
        "Current difficulty",
        f"{current_difficulty / 1e12:,.2f} T" if current_difficulty is not None else "Unavailable",
    )
    right.metric("Historical daily points", f"{len(data):,}")

    data["HashRate_EH_s"] = data["HashRate"] / 1e18
    fig = px.line(
        data,
        x="time",
        y="HashRate_EH_s",
        title="Estimated Bitcoin network hashrate",
        labels={"time": "Observation date (UTC)", "HashRate_EH_s": "Mean hashrate (EH/s)"},
    )
    fig.update_layout(height=360, margin=dict(l=12, r=12, t=52, b=16), autosize=True)
    st.plotly_chart(fig, use_container_width=True, config={"responsive": True, "displayModeBar": False})

    st.subheader("Network difficulty")
    if snapshot.difficulty.empty:
        st.info("No difficulty adjustment observations were returned for this window.")
    else:
        diff = snapshot.difficulty.copy()
        diff["difficulty_T"] = diff["difficulty"] / 1e12
        latest_diff = diff.iloc[-1]
        st.metric("Latest recorded difficulty", f"{latest_diff['difficulty_T']:,.2f} T")
        diff_fig = px.line(
            diff,
            x="time",
            y="difficulty_T",
            title="Bitcoin difficulty adjustment history",
            labels={"time": "Adjustment timestamp (UTC)", "difficulty_T": "Difficulty (trillions)"},
            markers=True,
        )
        diff_fig.update_layout(height=320, margin=dict(l=12, r=12, t=52, b=16), autosize=True)
        st.plotly_chart(diff_fig, use_container_width=True, config={"responsive": True, "displayModeBar": False})
        st.dataframe(
            diff.tail(20).rename(columns={"time": "Adjustment time (UTC)", "difficulty_T": "Difficulty (T)", "height": "Block height"}),
            use_container_width=True,
            hide_index=True,
        )

    with st.expander("Metric definitions and interpretation"):
        st.markdown(
            "**Hashrate**\n\n"
            "- Measures estimated computational work per second across the Bitcoin network.\n"
            "- Higher sustained hashrate generally means more aggregate mining work, but it is not a direct miner-profitability measure.\n"
            "- Short-term estimates are noisy; compare multi-week and multi-month trends.\n\n"
            "**Difficulty**\n\n"
            "- Protocol parameter adjusted every 2,016 blocks to target an average 10-minute block interval.\n"
            "- It adjusts mining competition, not the market price or miner profit directly.\n"
            "- No universal bullish/bearish threshold; interpret changes alongside hashrate, BTC price, fees, and energy economics.\n\n"
            "**Source and units:** mempool.space public REST API. Hashrate is converted from hashes/second to exahashes/second (EH/s); difficulty is displayed in trillions."
        )
    st.caption(
        "Hashrate is an estimate and difficulty is a protocol value. Neither reveals individual miner costs, "
        "debt, hedging, machine efficiency or realized margins. Hashprice, miner revenue, Puell Multiple "
        "and miner reserves are not included in this release."
    )
except MempoolMiningError as exc:
    st.error(f"Bitcoin mining data unavailable: {exc}")
    st.info("The page now uses mempool.space for hashrate and difficulty. Retry later if the public endpoint is temporarily unavailable.")
except (ValueError, KeyError, TypeError, IndexError) as exc:
    st.error(f"Unable to render mining data safely: {exc}")

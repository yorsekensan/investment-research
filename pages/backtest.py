import plotly.graph_objects as go
import streamlit as st

from analytics.halving_backtest import HALVINGS, build_signal_history, summarize_signals
from data_providers.coinmetrics_price_history import (
    SOURCE, HistoricalPriceError, fetch_btc_price_history,
)

st.title("Halving Cycle & Strategy Validation")
st.caption(
    "Historical BTC close-based signal study. This is a validation lab, not a prediction "
    "or execution system. Signals are evaluated from the next daily observation."
)
st.info(
    "Price source: Coin Metrics Community PriceUSD (daily USD reference close). "
    "This provides long history for cycle comparisons but is not exchange OHLCV; "
    "fees, slippage, intraday fills and ETF/macro/mining point-in-time histories are not simulated."
)

@st.cache_data(ttl=21600, show_spinner=False)
def load_history():
    return fetch_btc_price_history()

try:
    with st.spinner("Loading and validating long-history BTC daily prices..."):
        prices, retrieved_at = load_history()
    history = build_signal_history(prices)
    first, last = history["time"].min(), history["time"].max()
    st.caption(
        f"Source: {SOURCE} · Retrieved: {retrieved_at:%Y-%m-%d %H:%M UTC} · "
        f"Coverage: {first:%Y-%m-%d} to {last:%Y-%m-%d} · "
        f"{len(history):,} valid daily observations"
    )
    cycle_summary = summarize_signals(history)
    st.subheader("Halving cycle comparison")
    st.dataframe(cycle_summary, use_container_width=True, hide_index=True)
    st.caption(
        "Positive BUY outcome means BTC was higher after the stated horizon. "
        "For REDUCE, negative forward return is the desired downside-avoidance outcome; "
        "the table reports positive-return percentage and average return so the direction is explicit."
    )

    st.subheader("Cycle phase breakdown (including pre-halving year)")
    phase_summary = summarize_signals(history[history["halving_cycle"] != "Outside halving study"], "cycle_phase")
    st.dataframe(phase_summary, use_container_width=True, hide_index=True)

    st.subheader("BTC price and historical signals")
    figure = go.Figure()
    figure.add_trace(go.Scatter(x=history["time"], y=history["close"], name="BTC PriceUSD", mode="lines"))
    buys = history[history["action"] == "BUY"]
    reduces = history[history["action"] == "REDUCE"]
    figure.add_trace(go.Scatter(x=buys["time"], y=buys["close"], name="BUY", mode="markers",
                                marker=dict(symbol="triangle-up", size=8)))
    figure.add_trace(go.Scatter(x=reduces["time"], y=reduces["close"], name="REDUCE", mode="markers",
                                marker=dict(symbol="triangle-down", size=8)))
    for label, date in HALVINGS:
        figure.add_vline(x=date, line_dash="dash", opacity=0.45,
                         annotation_text=label, annotation_position="top")
    figure.update_layout(height=560, yaxis_type="log", xaxis_title="UTC date",
                         yaxis_title="USD (log scale)", legend_orientation="h")
    st.plotly_chart(figure, use_container_width=True)

    with st.expander("Methodology, limitations and interpretation", expanded=False):
        st.markdown(
            "- **Regime:** Bull when close > MA200 and MA50 > MA200; Bear when close < MA200 and MA50 < MA200; otherwise Neutral.\n"
            "- **BUY:** Bull regime + EMA13 > EMA21 + Stoch RSI %K crosses up through 20.\n"
            "- **REDUCE:** Bear regime + EMA13 < EMA21 + Stoch RSI %K crosses down through 80. This is a research label, not an instruction to sell.\n"
            "- **WAIT:** all other observations.\n"
            "- **Indicators:** close-based MA50/200, EMA13/21 and Stoch RSI(5,5,3,3), calculated only with data available at that daily observation.\n"
            "- **Forward returns:** begin at the next daily observation after signal generation; 30/90/180-observation horizons.\n"
            "- **Cycle boundaries:** halving dates 28 Nov 2012, 9 Jul 2016, 11 May 2020 and 20 Apr 2024. Current cycle is incomplete.\n"
            "- **Cycle phases:** post-halving 0–364 days, expansion 365–899 days, late cycle 900+ days. These are descriptive buckets, not assumed market truths.\n"
            "- **Important:** Coin Metrics PriceUSD is a daily USD reference close. The earliest cycle can be studied, but historical provider coverage and methodology are not identical to modern exchange candles.\n"
            "- This first version validates indicator signal outcomes, not a portfolio strategy. It does not claim profitability or account for fees, slippage, tax, position sizing or opportunity cost."
        )
    st.subheader("Signal history")
    st.dataframe(
        history[["time", "close", "halving_cycle", "cycle_phase", "regime", "action",
                 "forward_return_30d", "forward_return_90d", "forward_return_180d"]].tail(500),
        use_container_width=True, hide_index=True,
    )
except HistoricalPriceError as exc:
    st.error(f"Historical BTC price data unavailable: {exc}")
    st.caption("No fallback or synthetic price history is substituted.")
except (ValueError, KeyError) as exc:
    st.error(f"Unable to calculate historical validation safely: {exc}")

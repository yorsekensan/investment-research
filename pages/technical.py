from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yaml
from plotly.subplots import make_subplots

from analytics.technical import calculate_indicators
from data_providers.binance_spot import MarketDataError, fetch_btc_ohlcv


st.title("Technical Analysis")
st.caption(
    "Higher-timeframe Bitcoin research. Indicator lengths are counted in completed candles (bars), "
    "not fixed calendar days."
)

config_path = Path(__file__).resolve().parents[1] / "config" / "indicators.yaml"
with config_path.open("r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

timeframes = config["timeframes"]["options"]
default_timeframe = config["timeframes"]["default"]
st.markdown("**Chart timeframe**")
selected_timeframe = st.radio(
    "Chart timeframe",
    options=timeframes,
    index=timeframes.index(default_timeframe),
    format_func=lambda value: {"1D": "Daily", "1W": "Weekly", "1M": "Monthly"}[value],
    horizontal=True,
    label_visibility="collapsed",
    key="technical_timeframe",
    help="Choose Daily, Weekly or Monthly candles. Indicator lengths are counted in completed candles.",
)
timeframe_labels = {"1D": "Daily", "1W": "Weekly", "1M": "Monthly"}
st.caption(f"Viewing **{timeframe_labels[selected_timeframe]}** candles.")

history_options = {
    "1D": {"3M": 90, "6M": 180, "1Y": 365, "ALL": None},
    "1W": {"6M": 26, "1Y": 52, "2Y": 104, "ALL": None},
    "1M": {"1Y": 12, "3Y": 36, "5Y": 60, "ALL": None},
}
st.markdown("**Visible chart history**")
selected_history = st.radio(
    "Visible chart history",
    options=list(history_options[selected_timeframe]),
    index=1,
    horizontal=True,
    label_visibility="collapsed",
    key=f"technical_history_{selected_timeframe}",
    help="This changes only the chart window. Indicators are still calculated using all available completed candles.",
)

@st.cache_data(ttl=300, show_spinner=False)
def load_market_snapshot(timeframe: str):
    return fetch_btc_ohlcv(timeframe=timeframe, limit=1000)


try:
    with st.spinner("Fetching BTC spot candles and validating the latest data..."):
        snapshot = load_market_snapshot(selected_timeframe)
        indicators = calculate_indicators(snapshot.candles, selected_timeframe)

    closed = indicators.loc[indicators["is_closed"]].copy()
    if closed.empty:
        st.warning("No completed candles are currently available from the provider.")
        st.stop()

    latest = closed.iloc[-1]
    visible_count = history_options[selected_timeframe][selected_history]
    chart_data = closed.tail(visible_count).copy() if visible_count else closed.copy()
    st.caption(
        f"Source: **{snapshot.source}** · Symbol: **{snapshot.symbol}** · "
        f"Price: **USDT per BTC** · Volume: **BTC**"
    )
    st.caption(
        f"Retrieved: {snapshot.retrieved_at:%Y-%m-%d %H:%M:%S UTC} · "
        f"Provider server time: {snapshot.provider_server_time:%Y-%m-%d %H:%M:%S UTC} · "
        f"Latest completed candle close: {latest['close_time']:%Y-%m-%d %H:%M UTC}"
    )
    st.markdown(
        "Data source: Binance Spot BTCUSDT market data · Non-commercial research under "
        "[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · "
        "[Binance API Market Data Terms](https://bin.bnbstatic.com/static/cms/cg08ou2ak0tn7mcplvfg/file/357e770240217327e18cb0709bffb5012253c00efaa7b52eb96add4d2fdb99c9.pdf)."
    )

    def display_value(value, suffix=""):
        if pd.isna(value):
            return "Unavailable"
        return f"{value:,.2f}{suffix}"

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("BTC Close", display_value(latest["close"], " USDT"))
    c2.metric("MA 50", display_value(latest["ma_50"], " USDT"))
    c3.metric("MA 200", display_value(latest["ma_200"], " USDT"))
    c4.metric("Stoch RSI %K", display_value(latest["stoch_rsi_k"]))

    figure = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        row_heights=[0.72, 0.28],
        subplot_titles=("BTCUSDT · Completed candles and moving averages", "Stochastic RSI 14,5,3,3"),
    )
    figure.add_trace(
        go.Candlestick(
            x=chart_data["close_time"],
            open=chart_data["open"],
            high=chart_data["high"],
            low=chart_data["low"],
            close=chart_data["close"],
            name="BTCUSDT",
        ),
        row=1,
        col=1,
    )
    for column, label in (
        ("ma_50", "MA 50"),
        ("ma_200", "MA 200"),
        ("ema_13", "EMA 13"),
        ("ema_21", "EMA 21"),
    ):
        figure.add_trace(
            go.Scatter(x=chart_data["close_time"], y=chart_data[column], mode="lines", name=label),
            row=1,
            col=1,
        )
    figure.add_trace(
        go.Scatter(x=chart_data["close_time"], y=chart_data["stoch_rsi_k"], mode="lines", name="%K"),
        row=2,
        col=1,
    )
    figure.add_trace(
        go.Scatter(x=chart_data["close_time"], y=chart_data["stoch_rsi_d"], mode="lines", name="%D"),
        row=2,
        col=1,
    )
    figure.add_hrect(y0=0, y1=20, fillcolor="rgba(100,100,100,0.10)", line_width=0, row=2, col=1)
    figure.add_hrect(y0=80, y1=100, fillcolor="rgba(100,100,100,0.10)", line_width=0, row=2, col=1)
    figure.update_yaxes(title_text="USDT per BTC", row=1, col=1)
    figure.update_yaxes(title_text="0–100", range=[0, 100], row=2, col=1)
    figure.update_layout(
        height=590,
        xaxis_rangeslider_visible=False,
        legend_orientation="h",
        legend_y=1.02,
        margin=dict(l=12, r=12, t=58, b=16),
        autosize=True,
    )
    st.plotly_chart(figure, use_container_width=True, config={"responsive": True, "displayModeBar": False})
    st.caption(
        f"Chart window: **{selected_history}** · {len(chart_data):,} completed candles shown. "
        "The selected window affects display only; all available completed candles are used for indicator calculations."
    )

    st.caption(
        "Only completed candles are included in indicator calculations. The current forming candle, "
        "if present in the provider response, is excluded. Shaded Stoch RSI zones (0–20 / 80–100) "
        "are conventional context zones, not standalone reversal signals."
    )

    with st.expander("Indicator methodology and data limitations", expanded=False):
        st.markdown(
            "- **MA 50/200:** arithmetic average of completed closing prices.\n"
            "- **EMA 13/21:** seeded with the first N-bar arithmetic average, then recursively smoothed.\n"
            "- **Stochastic RSI 14,5,3,3:** Wilder RSI(14), stochastic lookback 5, %K SMA(3), %D SMA(3).\n"
            "- Missing warm-up history and undefined Stochastic RSI remain unavailable; no zero-fill or forward-fill.\n"
            "- Source is Binance Spot BTCUSDT, not a consolidated USD market index. USDT may differ slightly from USD.\n"
            "- The adapter retrieves up to 1,000 candles. MA 200 on monthly candles needs 200 completed months."
        )
    with st.expander("Latest completed candle data", expanded=False):
        st.dataframe(closed.tail(20), use_container_width=True, hide_index=True)

except MarketDataError as exc:
    st.error(f"BTC market data is currently unavailable: {exc}")
    st.info("No substitute values are displayed. Try refreshing later; the source and calculation rules remain documented.")
except (ValueError, KeyError) as exc:
    st.error(f"Unable to render technical data safely: {exc}")

st.divider()
for group in config.get("groups", []):
    st.subheader(group["name"])
    for indicator in group.get("indicators", []):
        with st.expander(f'{indicator["name"]} · {indicator["parameters"]}'):
            st.markdown(f'**What it is:** {indicator["what"]}')
            st.markdown(f'**Measures:** {indicator["measures"]}')
            st.markdown(f'**How to read it:** {indicator["reading"]}')
            st.markdown(f'**Threshold guidance:** {indicator["thresholds"]}')
            st.markdown(f'**Caveats:** {indicator["caveats"]}')

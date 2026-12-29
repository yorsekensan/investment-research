import streamlit as st
import yaml
from pathlib import Path

st.title("Technical Analysis")
st.caption("Higher-timeframe Bitcoin research. Indicator lengths are counted in completed candles (bars), not fixed calendar days.")

config_path = Path(__file__).resolve().parents[1] / "config" / "indicators.yaml"
with config_path.open("r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

timeframes = config["timeframes"]["options"]
default_timeframe = config["timeframes"]["default"]
selected_timeframe = st.selectbox(
    "Chart timeframe",
    options=timeframes,
    index=timeframes.index(default_timeframe),
    help="Changing timeframe changes the duration represented by every MA, EMA, and Stochastic RSI period.",
)

interval_descriptions = {
    "1D": "1 day per candle",
    "1W": "1 week per candle",
    "1M": "1 calendar month per candle",
}
st.caption(f"Selected: **{selected_timeframe}** · {interval_descriptions[selected_timeframe]}")

st.info("The indicator calculation engine and unit tests are included. CI validation is pending, and a live BTC market-data provider is not connected yet, so no chart values or market interpretations are displayed.")

with st.expander("Calculation engine status and rules"):
    st.markdown(
        "- Only completed candles are accepted; forming candles are filtered out.\n"
        "- OHLCV values, timestamps, and duplicate candle closes are validated.\n"
        "- MA 50/200 use arithmetic averages; EMA 13/21 use an SMA seed and recursive EMA.\n"
        "- Stochastic RSI uses Wilder RSI(5), stochastic lookback 5, and 3/3 simple smoothing.\n"
        "- Insufficient history and undefined Stochastic RSI values remain unavailable."
    )

for group in config.get("groups", []):
    st.subheader(group["name"])
    for indicator in group.get("indicators", []):
        with st.expander(f'{indicator["name"]} · {indicator["parameters"]}'):
            st.markdown(f'**What it is:** {indicator["what"]}')
            st.markdown(f'**Measures:** {indicator["measures"]}')
            st.markdown(f'**How to read it:** {indicator["reading"]}')
            st.markdown(f'**Threshold guidance:** {indicator["thresholds"]}')
            st.markdown(f'**Caveats:** {indicator["caveats"]}')

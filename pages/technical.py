import streamlit as st
import yaml
from pathlib import Path

st.title("Technical Analysis")
st.caption("Exchange-style chart intervals. Indicator lengths are counted in candles (bars), not fixed calendar days.")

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
    "15m": "15 minutes per candle",
    "30m": "30 minutes per candle",
    "1h": "1 hour per candle",
    "2h": "2 hours per candle",
    "4h": "4 hours per candle",
    "6h": "6 hours per candle",
    "8h": "8 hours per candle",
    "12h": "12 hours per candle",
    "1D": "1 day per candle",
    "3D": "3 days per candle",
    "1W": "1 week per candle",
    "1M": "1 calendar month per candle",
}
st.caption(f"Selected: **{selected_timeframe}** · {interval_descriptions[selected_timeframe]}")
st.warning("Price history provider is not connected. Charts, values, and signals are intentionally unavailable.")
st.caption("Only completed candles will be used for indicator values; the currently forming candle will not trigger a confirmed signal.")

for group in config.get("groups", []):
    st.subheader(group["name"])
    for indicator in group.get("indicators", []):
        with st.expander(f'{indicator["name"]} · {indicator["parameters"]}'):
            st.markdown(f'**What it is:** {indicator["what"]}')
            st.markdown(f'**Measures:** {indicator["measures"]}')
            st.markdown(f'**How to read it:** {indicator["reading"]}')
            st.markdown(f'**Threshold guidance:** {indicator["thresholds"]}')
            st.markdown(f'**Caveats:** {indicator["caveats"]}')

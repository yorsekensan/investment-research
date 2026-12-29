import streamlit as st
import yaml
from pathlib import Path

st.title("Technical Analysis")
st.caption("Indicator definitions and methodology — no live readings until a validated price feed is connected.")

config_path = Path(__file__).resolve().parents[1] / "config" / "indicators.yaml"
with config_path.open("r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

st.warning("Price history provider is not connected. Charts, values, and signals are intentionally unavailable.")
for group in config.get("groups", []):
    st.subheader(group["name"])
    for indicator in group.get("indicators", []):
        with st.expander(f'{indicator["name"]} · {indicator["parameters"]}'):
            st.markdown(f'**What it is:** {indicator["what"]}')
            st.markdown(f'**Measures:** {indicator["measures"]}')
            st.markdown(f'**How to read it:** {indicator["reading"]}')
            st.markdown(f'**Threshold guidance:** {indicator["thresholds"]}')
            st.markdown(f'**Caveats:** {indicator["caveats"]}')

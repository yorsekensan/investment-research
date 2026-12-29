import os
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from data_providers.sosovalue_etf import ETFDataError, fetch_us_btc_etf_flows

st.title("US Spot Bitcoin ETF Flows")
st.caption("Aggregated fund flows and assets. ETF flows are not equivalent to all spot-market BTC purchases or sales.")

def configured_api_key():
    key = os.getenv("SOSOVALUE_API_KEY", "").strip()
    try:
        key = str(st.secrets.get("SOSOVALUE_API_KEY", key)).strip()
    except Exception:
        pass
    return key or None

@st.cache_data(ttl=3600, show_spinner=False)
def load_etf_flows(api_key):
    return fetch_us_btc_etf_flows(api_key=api_key, limit=30)

api_key = configured_api_key()
if not api_key:
    st.warning("ETF data integration is implemented but not activated: API key is not configured.")
    st.markdown("Create a free SoSoValue API key, then add it in Streamlit Cloud → App settings → Secrets:")
    st.code('SOSOVALUE_API_KEY = "YOUR_API_KEY"', language="toml")
    st.warning("SoSoValue Free prohibits redistribution. If this dashboard is publicly accessible, do not add the key until SoSoValue confirms this display is permitted or app access is restricted.")
    st.caption("The key is not stored in this repository. Free quota: 10,000 calls/month; no paid upgrade is configured.")
else:
    try:
        with st.spinner("Fetching US spot BTC ETF flow history..."):
            snapshot = load_etf_flows(api_key)
        data = snapshot.data.copy()
        settled = data.loc[data["total_net_inflow"].notna()].copy()
        st.caption(f"Source: **{snapshot.source}** · Market: **US spot BTC ETFs** · Currency: **USD** · Retrieved: **{snapshot.retrieved_at:%Y-%m-%d %H:%M UTC}**")
        st.caption("Free-plan API history is rolling one month. Trading days only; newest observation may be unsettled (T+1).")
        if settled.empty:
            st.warning("No settled net-flow observations are available yet.")
        else:
            latest = settled.iloc[-1]
            c1, c2, c3 = st.columns(3)
            c1.metric("Latest settled net flow", f"USD {latest['total_net_inflow'] / 1e6:,.1f}M", help=f"Date: {latest['date']:%Y-%m-%d}")
            c2.metric("Latest settled net assets", "Unavailable" if pd.isna(latest["total_net_assets"]) else f"USD {latest['total_net_assets'] / 1e9:,.2f}B")
            c3.metric("Cumulative net inflow", "Unavailable" if pd.isna(latest["cum_net_inflow"]) else f"USD {latest['cum_net_inflow'] / 1e9:,.2f}B")
            fig = go.Figure(go.Bar(x=settled["date"], y=settled["total_net_inflow"] / 1e6, name="Daily net flow"))
            fig.update_layout(title="Daily US Spot BTC ETF Net Flow", yaxis_title="USD millions", xaxis_title="Observation date", height=390)
            st.plotly_chart(fig, use_container_width=True)
            cumulative = settled.dropna(subset=["cum_net_inflow"])
            if not cumulative.empty:
                fig2 = go.Figure(go.Scatter(x=cumulative["date"], y=cumulative["cum_net_inflow"] / 1e9, mode="lines+markers", name="Cumulative net inflow"))
                fig2.update_layout(title="Cumulative US Spot BTC ETF Net Inflow", yaxis_title="USD billions", xaxis_title="Observation date", height=350)
                st.plotly_chart(fig2, use_container_width=True)
        with st.expander("Metric definitions and interpretation"):
            st.markdown(
                "**Daily net inflow** — net creations/redemptions reported across covered funds. Positive means net inflow; negative means net outflow. It is not a direct measure of all BTC spot purchases/sales.\n\n"
                "**Cumulative net inflow** — provider-reported cumulative flow; it is not the same as AUM because price changes and fund mechanics affect net assets.\n\n"
                "**Total net assets** — reported fund assets in USD, a stock measure rather than a daily flow.\n\n"
                "**Total value traded** — trading turnover, not net inflow and never a flow proxy.\n\n"
                "**T+1 and thresholds** — newest flow fields can be null until settlement. Nulls are preserved and excluded from settled headline values. There is no universal bullish/bearish dollar threshold; assess persistence, scale relative to AUM, price response and liquidity context."
            )
        with st.expander("Latest provider observations"):
            st.dataframe(data.tail(30), use_container_width=True, hide_index=True)
    except ETFDataError as exc:
        st.error(f"BTC ETF flow data is currently unavailable: {exc}")
        st.info("No zero-fill, proxy, or paid-tier substitute is displayed. Check API quota/key configuration and retry later.")

"""Private, non-commercial US spot BTC ETF flow research page."""
import os

import plotly.express as px
import streamlit as st

from data_providers.cryptoetf import CryptoETFDataError, fetch_btc_etf_flows


st.title("US Spot Bitcoin ETF Flows")
st.caption("Daily net creations/redemptions and current fund assets.")
st.markdown(
    'Data source: [CryptoETF API](https://cryptoetf.today/en/api) · '
    '[Terms](https://cryptoetf.today/en/terms). Free API use is limited to '
    'personal, non-commercial research and requires visible attribution.'
)

api_key = st.secrets.get("CRYPTOETF_API_KEY", "") or os.getenv("CRYPTOETF_API_KEY", "")
private_ack = str(
    st.secrets.get("CRYPTOETF_PRIVATE_USE_ACK", "") or
    os.getenv("CRYPTOETF_PRIVATE_USE_ACK", "")
).lower() == "true"

if not api_key:
    st.info(
        "ETF flow data is not configured. Create a free API key at "
        "https://cryptoetf.today/en/api and set CRYPTOETF_API_KEY in Streamlit "
        "secrets or the environment."
    )
elif not private_ack:
    st.warning(
        "The CryptoETF Free plan is for personal, non-commercial use. "
        "Set CRYPTOETF_PRIVATE_USE_ACK=true only when this dashboard is private "
        "and not publicly accessible. Public display requires an eligible plan."
    )
else:
    @st.cache_data(ttl=3600, show_spinner=False)
    def load_cryptoetf_snapshot(key: str):
        return fetch_btc_etf_flows(key)

    try:
        with st.spinner("Loading ETF flow data…"):
            snapshot = load_cryptoetf_snapshot(api_key)

        if snapshot.flows.empty:
            st.warning("No ETF flow observations are currently available.")
        else:
            latest = snapshot.flows.dropna(subset=["total_net_flow_usd_m"]).iloc[-1]
            left, middle, right = st.columns(3)
            left.metric(
                "Latest daily net flow",
                f"${latest['total_net_flow_usd_m']:,.1f}M",
                help="Provider-reported aggregate net creations/redemptions, USD millions.",
            )
            middle.metric(
                "BTC ETF net assets",
                (
                    f"${snapshot.total_net_assets_usd_m:,.1f}M"
                    if snapshot.total_net_assets_usd_m is not None else "Unavailable"
                ),
                help="Current snapshot; not historical daily AUM.",
            )
            right.metric("History window", f"{snapshot.history_window_days} days")
            st.caption(
                f"Latest flow date: {latest['date']} · "
                f"Provider updated: {snapshot.provider_updated_at or 'not supplied'} · "
                f"Retrieved: {snapshot.retrieved_at.isoformat()}"
            )

            chart_data = snapshot.flows.dropna(subset=["total_net_flow_usd_m"])
            fig = px.bar(
                chart_data,
                x="date",
                y="total_net_flow_usd_m",
                title="Daily US spot BTC ETF net flows",
                labels={"date": "Reporting date (UTC)", "total_net_flow_usd_m": "Net flow (USD M)"},
            )
            fig.add_hline(y=0, line_width=1, line_dash="dash")
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Fund-level flows")
            available_dates = sorted(snapshot.funds["date"].dropna().unique(), reverse=True)
            if available_dates:
                selected_date = st.selectbox("Reporting date", available_dates)
                selected = snapshot.funds[snapshot.funds["date"] == selected_date].copy()
                selected = selected.rename(columns={
                    "ticker": "ETF",
                    "issuer": "Issuer",
                    "net_flow_usd_m": "Net flow (USD M)",
                })
                st.dataframe(
                    selected[["ETF", "Issuer", "Net flow (USD M)"]],
                    hide_index=True,
                    use_container_width=True,
                )

            if not snapshot.fund_assets.empty:
                st.subheader("Current fund assets")
                aum = snapshot.fund_assets.dropna(subset=["net_assets_usd_m"]).copy()
                if not aum.empty:
                    aum = aum.rename(columns={
                        "ticker": "ETF",
                        "name": "Fund",
                        "issuer": "Issuer",
                        "net_assets_usd_m": "Net assets (USD M)",
                        "coins_held": "BTC held",
                        "net_assets_date": "AUM date",
                    })
                    st.dataframe(
                        aum[["ETF", "Fund", "Issuer", "Net assets (USD M)", "BTC held", "AUM date"]],
                        hide_index=True,
                        use_container_width=True,
                    )

            st.caption(
                "Flows are reported in USD millions. A null fund value means not reported, "
                "not zero. BTC ETF flows are not a tape of spot-market BTC executions. "
                "The provider's Free API history is limited to 30 days; no long-term "
                "history is inferred. Traded value is not supplied by this endpoint."
            )
    except CryptoETFDataError as exc:
        st.error(f"ETF data unavailable: {exc}")
        st.caption("No synthetic values or alternate-provider substitution is used.")

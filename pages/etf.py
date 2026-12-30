"""Private, non-commercial US spot BTC ETF flow research page."""
import os

import plotly.express as px
import streamlit as st

from data_providers.cryptoetf import CryptoETFDataError, fetch_btc_etf_flows
from data_providers.github_app import GitHubAppAuthError, create_installation_token
from data_providers.freshness import format_observation_age
from data_providers.private_use import is_private_etf_use_confirmed
from data_providers.cryptoetf_archive import (
    CryptoETFArchiveError,
    fetch_private_cryptoetf_archive,
    merge_archive_with_live,
)


st.title("US Spot Bitcoin ETF Flows")
st.caption("Daily net creations/redemptions, fund-level positioning, and archived AUM snapshots.")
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
private_app_access_confirmed = str(
    st.secrets.get("CRYPTOETF_PRIVATE_APP_ACCESS_CONFIRMED", "") or
    os.getenv("CRYPTOETF_PRIVATE_APP_ACCESS_CONFIRMED", "")
).lower() == "true"
private_use_confirmed = is_private_etf_use_confirmed(
    private_ack, private_app_access_confirmed
)
github_app_id = st.secrets.get("GITHUB_APP_ID", "") or os.getenv("GITHUB_APP_ID", "")
github_installation_id = (
    st.secrets.get("GITHUB_APP_INSTALLATION_ID", "") or
    os.getenv("GITHUB_APP_INSTALLATION_ID", "")
)
github_app_private_key = (
    st.secrets.get("GITHUB_APP_PRIVATE_KEY", "") or
    os.getenv("GITHUB_APP_PRIVATE_KEY", "")
)

if not api_key:
    st.info(
        "ETF flow data is not configured. Create a free API key at "
        "https://cryptoetf.today/en/api and set CRYPTOETF_API_KEY in Streamlit "
        "secrets or the environment."
    )
elif not private_use_confirmed:
    st.warning(
        "ETF data is disabled until private-use conditions are explicitly confirmed. "
        "The CryptoETF Free plan requires a private, non-commercial dashboard. "
        "First restrict this Streamlit app to approved users in the app's sharing settings; "
        "a private GitHub repository or an acknowledgement secret does not make the app private. "
        "Then set CRYPTOETF_PRIVATE_USE_ACK=true and "
        "CRYPTOETF_PRIVATE_APP_ACCESS_CONFIRMED=true in Streamlit secrets. "
        "Public display requires an eligible CryptoETF plan."
    )
else:
    @st.cache_data(ttl=3600, show_spinner=False)
    def load_cryptoetf_snapshot(key: str):
        return fetch_btc_etf_flows(key)

    @st.cache_data(ttl=3000, show_spinner=False)
    def load_github_app_token(app_id: str, installation_id: str, private_key: str):
        return create_installation_token(app_id, installation_id, private_key)

    @st.cache_data(ttl=3600, show_spinner=False)
    def load_private_archive(token: str):
        return fetch_private_cryptoetf_archive(token)

    try:
        with st.spinner("Loading ETF flow data…"):
            snapshot = load_cryptoetf_snapshot(api_key)
        archive_loaded = False
        aum_history = None
        archive_error = None

        if github_app_id and github_installation_id and github_app_private_key:
            try:
                installation_token = load_github_app_token(
                    str(github_app_id), str(github_installation_id), str(github_app_private_key)
                )
                archive = load_private_archive(installation_token)
                snapshot, aum_history = merge_archive_with_live(snapshot, archive)
                archive_loaded = True
            except (GitHubAppAuthError, CryptoETFArchiveError, ValueError) as exc:
                archive_error = str(exc)
        else:
            st.info(
                "Historical archive is not connected yet. Configure GITHUB_APP_ID, "
                "GITHUB_APP_INSTALLATION_ID, and GITHUB_APP_PRIVATE_KEY in Streamlit "
                "Secrets to enable automatic GitHub App authentication. The live "
                "CryptoETF API view remains limited to its rolling 30-day window."
            )

        if archive_error:
            st.warning(
                "Private historical archive could not be loaded. Showing the "
                "live CryptoETF API window only; no archived values are substituted."
            )
            st.caption(archive_error)

        valid_flows = snapshot.flows.dropna(subset=["total_net_flow_usd_m"])
        archive_count = archive.flow_observation_count if archive_loaded else 0
        archive_status = (
            "AVAILABLE" if archive_loaded and archive_count > 0
            else "EMPTY" if archive_loaded
            else "UNAVAILABLE"
        )
        live_status = "AVAILABLE" if not valid_flows.empty else "EMPTY"
        st.subheader("Data reliability")
        health_left, health_middle, health_right = st.columns(3)
        health_left.metric("Live API", live_status)
        health_middle.metric(
            "Provider update age",
            format_observation_age(snapshot.provider_updated_at),
            help="Age is shown as reported; no universal stale threshold is imposed because market holidays and provider publication cadence vary.",
        )
        health_right.metric("Private archive", archive_status)
        if archive_loaded:
            st.caption(
                f"Archive coverage: {archive.first_flow_date or '—'} to "
                f"{archive.last_flow_date or '—'} · {archive_count:,} flow dates · "
                f"retrieved {archive.retrieved_at:%Y-%m-%d %H:%M UTC}. "
                "Archive retrieval time is distinct from the provider's observation date."
            )
        elif archive_error:
            st.caption(
                "Archive fallback is active: this page uses only the live rolling API window. "
                "Historical archive values are not inferred or substituted."
            )
        else:
            st.caption(
                "Private archive is not connected. Historical coverage is unavailable; "
                "the live provider window remains limited."
            )

        if snapshot.flows.empty or valid_flows.empty:
            st.warning("No aggregate ETF flow observations are currently available.")
        else:
            latest = valid_flows.iloc[-1]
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
            right.metric(
                "Flow observations",
                f"{len(snapshot.flows):,} days",
                help="Unique reporting dates after archive/live de-duplication.",
            )
            st.caption(
                f"Latest flow date: {latest['date']} · "
                f"Provider updated: {snapshot.provider_updated_at or 'not supplied'} · "
                f"Retrieved: {snapshot.retrieved_at.isoformat()}"
            )
            if archive_loaded:
                st.caption(
                    f"Private archive: {archive.flow_observation_count:,} daily records · "
                    f"{archive.first_flow_date} to {archive.last_flow_date} · "
                    f"Archive retrieved: {archive.retrieved_at.isoformat()}. "
                    "Live API values take precedence for matching reporting dates."
                )

            chart_data = valid_flows.copy()
            fig = px.bar(
                chart_data,
                x="date",
                y="total_net_flow_usd_m",
                title="Daily US spot BTC ETF net flows",
                labels={"date": "Reporting date", "total_net_flow_usd_m": "Net flow (USD M)"},
            )
            fig.add_hline(y=0, line_width=1, line_dash="dash")
            fig.update_layout(height=340, margin=dict(l=12, r=12, t=52, b=16), autosize=True)
            st.plotly_chart(fig, use_container_width=True, config={"responsive": True, "displayModeBar": False})

            with st.expander("Cumulative flow history", expanded=False):
                cumulative = chart_data.sort_values("date").copy()
                cumulative["cumulative_net_flow_usd_m"] = cumulative["total_net_flow_usd_m"].cumsum()
                cumulative_fig = px.line(
                    cumulative,
                    x="date",
                    y="cumulative_net_flow_usd_m",
                    title="Cumulative net flows since first available observation",
                    labels={"date": "Reporting date", "cumulative_net_flow_usd_m": "Cumulative net flow (USD M)"},
                )
                cumulative_fig.update_layout(height=320, margin=dict(l=12, r=12, t=52, b=16), autosize=True)
                st.plotly_chart(cumulative_fig, use_container_width=True, config={"responsive": True, "displayModeBar": False})
                st.caption(
                    "Cumulative flow starts at the earliest observation available in this archive; "
                    "it is not represented as the lifetime cumulative flow since ETF launch."
                )
    
    
            with st.expander("Fund-level daily detail", expanded=False):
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
    
    
            with st.expander("Fund cumulative flows", expanded=False):
                if archive_loaded and not snapshot.funds.empty:
                    st.subheader("Fund cumulative flows")
                    fund_totals = (
                        snapshot.funds.groupby(["ticker", "issuer"], dropna=False)["net_flow_usd_m"]
                        .sum(min_count=1)
                        .reset_index()
                        .sort_values("net_flow_usd_m", ascending=False, na_position="last")
                    )
                    fund_totals = fund_totals.rename(columns={
                        "ticker": "ETF",
                        "issuer": "Issuer",
                        "net_flow_usd_m": "Cumulative net flow (USD M)",
                    })
                    st.dataframe(fund_totals, hide_index=True, use_container_width=True)
                    st.caption(
                        "Fund cumulative totals cover only the reporting dates available in the archive. "
                        "Missing fund values remain missing and are not treated as zero."
                    )
    
    
            with st.expander("Current fund assets", expanded=False):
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
    
    
            with st.expander("Historical aggregate AUM", expanded=False):
                if archive_loaded and aum_history is not None and not aum_history.empty:
                    st.subheader("Historical aggregate AUM")
                    historical_aum = aum_history.dropna(subset=["total_net_assets_usd_m"])
                    if not historical_aum.empty:
                        aum_fig = px.line(
                            historical_aum,
                            x="date",
                            y="total_net_assets_usd_m",
                            title="BTC ETF aggregate net assets (reported snapshots)",
                            labels={"date": "Snapshot date", "total_net_assets_usd_m": "Net assets (USD M)"},
                        )
                        aum_fig.update_layout(height=320, margin=dict(l=12, r=12, t=52, b=16), autosize=True)
                        st.plotly_chart(aum_fig, use_container_width=True, config={"responsive": True, "displayModeBar": False})
                        st.caption(
                            "AUM is a point-in-time snapshot, not daily flow. Historical coverage begins "
                            "when snapshots have actually been archived; no backfill is fabricated."
                        )
    
    
            st.caption(
                "Flows are reported in USD millions. A null fund value means not reported, not zero. "
                "BTC ETF flows are not a tape of spot-market BTC executions. The provider's Free API "
                "history is limited to 30 days; longer history comes only from the private archive. "
                "Traded value is not supplied by this endpoint."
            )
    except CryptoETFDataError as exc:
        st.error(f"ETF data unavailable: {exc}")
        st.caption("No synthetic values or alternate-provider substitution is used.")

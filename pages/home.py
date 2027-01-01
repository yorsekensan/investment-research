import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

from analytics.technical import calculate_indicators
from data_providers.binance_spot import MarketDataError, fetch_btc_ohlcv
from data_providers.freshness import format_observation_age

st.markdown(
    """
    <div class="btc-hero">
      <div class="btc-eyebrow">BITCOIN MARKET INTELLIGENCE / LIVE RESEARCH TERMINAL</div>
      <h1>BTC Intelligence Terminal</h1>
      <div class="btc-hero-copy">
        A structured view of Bitcoin market behaviour, institutional demand,
        network fundamentals and macro liquidity. Built to separate observable
        facts from calculations, interpretation and uncertainty.
      </div>
      <div class="btc-chip-row">
        <span class="btc-chip">BTC only</span>
        <span class="btc-chip">Evidence first</span>
        <span class="btc-chip">Free-first data stack</span>
        <span class="btc-chip">No synthetic readings</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Live BTC market snapshot: same calculation engine and closed-candle policy as Technical.
@st.cache_data(ttl=300, show_spinner=False)
def load_overview_market_snapshot():
    snapshot = fetch_btc_ohlcv(timeframe="1D", limit=1000)
    indicators = calculate_indicators(snapshot.candles, "1D")
    return snapshot, indicators


st.markdown('<div class="btc-section-label">BTC market snapshot / daily</div>', unsafe_allow_html=True)
try:
    with st.spinner("Refreshing BTC daily market snapshot..."):
        market_snapshot, market_indicators = load_overview_market_snapshot()
    closed_market = market_indicators.loc[market_indicators["is_closed"]]
    if closed_market.empty:
        st.warning("No completed daily BTC candles are available.")
    else:
        latest_market = closed_market.iloc[-1]

        def overview_value(column, suffix=""):
            value = latest_market[column]
            return "Unavailable" if pd.isna(value) else f"{value:,.2f}{suffix}"

        price_cols = st.columns(3, gap="small")
        price_cols[0].metric("BTC close", overview_value("close", " USDT"))
        price_cols[1].metric("MA 50", overview_value("ma_50", " USDT"))
        price_cols[2].metric("MA 200", overview_value("ma_200", " USDT"))
        momentum_cols = st.columns(3, gap="small")
        momentum_cols[0].metric("EMA 13", overview_value("ema_13", " USDT"))
        momentum_cols[1].metric("EMA 21", overview_value("ema_21", " USDT"))
        momentum_cols[2].metric("Stoch RSI %K", overview_value("stoch_rsi_k"))
        st.caption(
            f"Binance Spot BTCUSDT · 1D completed candles only · "
            f"Latest close: {latest_market['close_time']:%Y-%m-%d %H:%M UTC} · "
            f"Retrieved: {market_snapshot.retrieved_at:%Y-%m-%d %H:%M UTC} · "
            f"Provider server: {market_snapshot.provider_server_time:%Y-%m-%d %H:%M UTC}"
        )
        st.caption("Raw price and indicator readings only — no composite score or buy/sell signal.")
except MarketDataError as exc:
    st.warning(f"BTC daily snapshot unavailable: {exc}")
    st.caption("No substitute or stale value is presented as live data.")

st.markdown('<div class="btc-section-label">TERMINAL MODULES</div>', unsafe_allow_html=True)

modules = [
    ("Technical", "INTEGRATED", "ready", "MA 50/200 · EMA 13/21 · Stochastic RSI 5,3,3. Completed-candle calculations from BTC spot market data.", "pages/technical.py"),
    ("ETF flows", "ACCESS GATED", "build", "CryptoETF live flow and private archive require confirmed permitted use and approved-user-only app access.", "pages/etf.py"),
    ("On-chain", "INTEGRATED", "ready", "Daily active-address observations from Coin Metrics Community. Addresses are not unique people or investors.", "pages/onchain.py"),
    ("Mining", "INTEGRATED", "ready", "Daily network HashRate from Coin Metrics Community. Difficulty and miner-economics metrics remain unavailable.", "pages/mining.py"),
    ("Macro & liquidity", "OPTIONAL CONFIG", "build", "FRED series require an API key plus confirmed personal-use and private-app conditions.", "pages/macro.py"),
]

st.caption("Module labels describe implementation/configuration state, not whether a provider is live right now. Operational data-source health is shown separately below.")
cols = st.columns(3, gap="medium")
for index, (name, status, status_class, description, page_path) in enumerate(modules):
    with cols[index % 3]:
        st.markdown(
            f"""
            <div class="btc-module">
              <div class="btc-module-top">
                <span class="btc-module-name">{name}</span>
                <span class="btc-module-status {status_class}">{status}</span>
              </div>
              <div class="btc-module-desc">{description}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.page_link(page_path, label=f"Open {name}", icon="↗", use_container_width=True)


st.markdown('<div class="btc-section-label">Operational data-source health</div>', unsafe_allow_html=True)
health_path = Path(__file__).resolve().parents[1] / "data_source_health_state.json"
try:
    health_state = json.loads(health_path.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError):
    health_state = {}

health_sources = health_state.get("sources", {})
health_updated_at = health_state.get("updated_at")
if not health_sources or not health_updated_at:
    st.info("Operational source-health snapshot is not available yet.")
else:
    try:
        checked_at = datetime.fromisoformat(health_updated_at.replace("Z", "+00:00"))
        checked_age = format_observation_age(checked_at)
    except (TypeError, ValueError):
        checked_age = "Invalid timestamp"
    st.caption(
        f"Last automated check: {health_updated_at} UTC · {checked_age}. "
        "This reports endpoint/schema checks, not upstream data-use permission."
    )
    source_labels = {
        "binance_spot_btcusdt": "Binance BTC spot",
        "coinmetrics_community_btc": "Coin Metrics Community",
    }
    visible_sources = [
        (source_id, record)
        for source_id, record in health_sources.items()
        if source_id in source_labels
    ]
    if visible_sources:
        health_cols = st.columns(len(visible_sources), gap="medium")
        for column, (source_id, record) in zip(health_cols, visible_sources):
            with column:
                # Endpoint/schema health and observation freshness are separate facts.
                # A healthy endpoint does not imply that its latest observation is current.
                endpoint_status = str(record.get("status", "unknown")).upper()
                column.metric("Endpoint / schema", endpoint_status)

                observed = record.get("latest_observation_at")
                if observed:
                    try:
                        observed_at = datetime.fromisoformat(observed.replace("Z", "+00:00"))
                        observation_age = format_observation_age(observed_at)
                    except (AttributeError, TypeError, ValueError):
                        observation_age = "Invalid timestamp"
                else:
                    observation_age = "Not supplied"

                column.metric("Latest observation age", observation_age)
                detail = record.get("message", "No diagnostic detail supplied.")
                if observed:
                    detail += f" Observation timestamp: {observed} UTC."
                st.caption(detail)
        st.caption(
            "Observation age is shown as a measurement, not a fresh/stale verdict. "
            "Interpret it against each metric's reporting cadence; no universal cutoff is assumed."
        )
    else:
        st.info("No currently monitored market-data sources are present in the latest snapshot.")

st.markdown('<div class="btc-section-label">Operating principles</div>', unsafe_allow_html=True)
rules = [
    ("01 / TRACEABILITY", "Every observation should identify its provider, unit, observation time and retrieval time."),
    ("02 / FRESHNESS", "Delayed, stale or unavailable data must be labelled. A cached value is not automatically live."),
    ("03 / NO FABRICATION", "Missing data stays missing. No zero-fill, silent proxy substitution or invented historical coverage."),
    ("04 / SEPARATION", "Raw facts, calculated metrics, interpretations and hypotheses are presented as distinct layers."),
]
rule_cols = st.columns(2, gap="medium")
for index, (title, description) in enumerate(rules):
    with rule_cols[index % 2]:
        st.markdown(
            f'<div class="btc-rule"><strong>{title}</strong><br>{description}</div>',
            unsafe_allow_html=True,
        )

st.markdown(
    """
    <div class="btc-footer">
      BTC INTELLIGENCE TERMINAL &nbsp;·&nbsp; PERSONAL RESEARCH SYSTEM
      <br>DATA BEFORE NARRATIVE. CONTEXT BEFORE CONVICTION.
    </div>
    """,
    unsafe_allow_html=True,
)

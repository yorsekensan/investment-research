import streamlit as st

st.markdown(
    """
    <div class="btc-hero">
      <div class="btc-eyebrow">Bitcoin research workspace / 01</div>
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

st.markdown('<div class="btc-section-label">Research coverage / module status</div>', unsafe_allow_html=True)

modules = [
    ("Technical", "READY", "ready", "MA 50/200 · EMA 13/21 · Stochastic RSI 5,3,3. Completed-candle calculations from BTC spot market data."),
    ("ETF flows", "INTEGRATED", "ready", "Provider flow observations and private historical archive. Coverage and archive availability remain explicit."),
    ("On-chain", "INITIAL DATA", "build", "Daily active-address observations from Coin Metrics Community. Valuation and holder metrics remain gated by source validation."),
    ("Mining", "HASHRATE INTEGRATED", "ready", "Daily estimated network hashrate is available. Difficulty history and miner-economics metrics remain unavailable pending source and rights validation."),
    ("Macro & liquidity", "SOURCE REVIEW", "build", "Macro series and update cadence are being assessed before any regime interpretation."),
    ("Research notes", "FRAMEWORK", "build", "Evidence log, scenario framing and uncertainty. No unsupported composite score."),
]

cols = st.columns(3, gap="medium")
for index, (name, status, status_class, description) in enumerate(modules):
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

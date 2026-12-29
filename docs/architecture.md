# Architecture

## Decision
Start with a modular monolith. The product is a personal BTC research platform; microservices and a separate API server add operational overhead before there is a demonstrated need.

## Logical layers
1. Presentation — Streamlit pages.
2. Provider adapters — transport, authentication, pagination, rate limits and provenance.
3. Validation / canonical contracts — timestamps, units, symbols, nullability and schema.
4. Analytics — deterministic indicator calculations and metric-specific methodology.
5. Research — evidence synthesis, scenario framing and uncertainty.
6. Storage — historical snapshots introduced with a tested persistence strategy.

## Technical engine
The technical engine accepts normalized OHLCV candles for 1D, 1W or 1M, filters forming candles, validates OHLCV integrity and calculates MA 50/200, seeded EMA 13/21 and Stochastic RSI 5,3,3. It does not fetch data or create signals. Insufficient history remains unavailable.

## Market data
Binance public market-data adapter supplies BTCUSDT candles. It is an exchange-specific view, not a global USD composite. See market_data_pipeline.md.

## On-chain/network data
Coin Metrics Community adapter retrieves only verified BTC daily AdrActCnt and HashRate. See onchain_network_metrics.md.

## ETF data
SoSoValue adapter retrieves aggregated US spot BTC ETF daily net flow, cumulative net flow, total net assets and traded value. It uses the v1 summary-history endpoint, requires a runtime API key, preserves unsettled T+1 nulls and fails closed on provider/quota errors. Free-plan history is rolling one month; this integration does not claim durable history. See etf_flows.md.

## Data contract requirements
Every observation retains metric/asset, observation and retrieval time, value/unit, provider/endpoint, frequency/publication lag, quality status and methodology version where derived. Never silently substitute a proxy.

## Runtime and persistence
Streamlit local disk is not durable on hosted environments. Before scheduled collection, choose and test persistent storage. GitHub Actions schedules are not guaranteed real-time.

## Secrets and quality gates
API keys belong in Streamlit secrets or GitHub Actions secrets, never source control or logs. Integrations require schema/timestamp/unit tests, rate-limit handling, stale-data policy, attribution/usage-rights review and documented refresh cadence.

# Architecture

## Decision

Start with a modular monolith. The product is a personal BTC research platform; microservices and a separate API server would add operational overhead before there is a demonstrated need.

## Logical layers

1. **Presentation** — Streamlit pages. Pages display validated data and research; they do not own provider-specific parsing.
2. **Provider adapters** — one adapter per external source, responsible for transport, authentication, pagination, rate limits, and source metadata.
3. **Validation / canonical contracts** — normalize timestamps, units, symbols, nullability, and provenance. Reject malformed or implausible payloads.
4. **Analytics** — deterministic indicator calculations and metric-specific methodology.
5. **Research** — evidence synthesis, scenario framing, and explicit uncertainty.
6. **Storage** — historical snapshots and metadata, introduced with a tested persistence strategy.

## Technical engine contract

The technical engine accepts normalized OHLCV candles for exactly one selected timeframe (1D, 1W, or 1M). Input must include UTC-normalizable open/close timestamps and an explicit boolean is_closed field. The engine filters out forming candles, validates OHLCV integrity and unique close timestamps, and calculates MA 50/200, seeded EMA 13/21, and Stochastic RSI 5,3,3. It does not fetch data, resample timeframes, or create signals.

Insufficient history and mathematically undefined values remain null/NaN. The UI must not convert them to zero or silently substitute another timeframe.

## Initial market-data integration

The initial BTC spot adapter uses Binance's public market-data-only REST endpoint for BTCUSDT candles. Provider parsing and UTC/candle-close normalization remain outside the analytics engine. The UI calls the adapter through a short-lived cache and displays provider, symbol, quote currency, volume unit, retrieval time, and provider server time. This is an exchange-specific market view, not a global USD composite.

See [Market Data Pipeline](market_data_pipeline.md) for endpoint, interval mapping, history, and reliability policy.

## Initial on-chain/network integration

The Coin Metrics Community adapter retrieves only BTC daily AdrActCnt and HashRate, after checking that both metrics are Community-accessible at daily frequency. The adapter validates asset, timestamps, numeric values, nulls, and duplicate observations; it records retrieval time separately from the latest observation time. It does not expose paid-only valuation or holder metrics.

See [On-chain Network Metrics](onchain_network_metrics.md) for definitions, coverage, and limitations.

## Initial ETF flow integration

The initial ETF page uses CryptoETF's BTC fund-flow endpoint and a separate BTC-only current-fund-AUM snapshot. The Free plan is limited to private non-commercial research with visible attribution; the page requires an operator acknowledgement and must not be deployed publicly under this plan. Flow history is rolling 30 days and daily T+1. Null fund flows remain missing, reported zero remains zero, and current AUM is not presented as historical AUM. Traded value is unavailable from the selected endpoint and is not proxied.

See [ETF Flows](etf_flows.md) for provider rights, API details, field semantics and limitations.

## Data contract requirements

Every observation should retain:
- metric identifier and asset
- observation timestamp (UTC) and retrieval timestamp (UTC)
- value and unit
- provider and source endpoint/series identifier
- frequency and expected publication lag
- quality/status (valid, delayed, stale, missing, revised, rejected)
- methodology/version where derived

Do not silently substitute a proxy for an unavailable metric. Proxies must be explicitly named and separately documented.

## Runtime and persistence

Streamlit is the initial user interface. Local ephemeral disk must not be treated as durable storage on hosted environments. Before scheduled collection is enabled, choose and test a persistence mechanism and retention policy. GitHub Actions schedules are not guaranteed real-time execution.

## Secrets and security

API keys belong in Streamlit secrets or GitHub Actions secrets, never in source control, YAML examples, logs, or screenshots. The application should start in a no-secret mode and clearly show which integrations are disabled.

## Quality gates

A data integration is production-eligible only after schema and timestamp validation, unit and timezone tests, rate-limit and retry behaviour, stale-data handling, provider attribution and usage-rights review, and documented refresh cadence.

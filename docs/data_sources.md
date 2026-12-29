# Data Sources & Free-Tier Policy

## Policy

The platform must remain usable without paid subscriptions. A provider is not approved merely because it has a free signup tier. Confirm endpoint coverage, history depth, quota, rate limits, attribution, licensing, redistribution terms, and whether automatic billing/overages can occur.

Never commit API keys. When a quota is exhausted, stop or defer requests and display the last valid observation with its timestamp and stale status; do not silently switch to an unverified provider.

## Candidate source register

| Domain | Candidate | Intended use | Known limitation / validation task |
|---|---|---|---|
| Market OHLCV | Binance Spot public market data | BTCUSDT candles at 1D, 1W, 1M | Public market-data-only endpoint requires no API key; max 1,000 candles/request. Current API Market Data Terms grant a non-commercial CC BY-NC-SA 4.0 licence; derivatives redistributed from the data must retain that licence. |
| On-chain/network | Coin Metrics Community API | BTC daily AdrActCnt and HashRate | Both metrics are verified as Community-accessible for BTC at 1d frequency (reviewed 2026-12-29). Community subset, history, and rate limits apply; other valuation/holder metrics remain disabled unless separately verified. |
| ETF | CryptoETF API | US spot BTC ETF aggregate + fund-level flows; current AUM snapshot | Active for private non-commercial research under Free plan; 30-day history, 60 RPM, daily T+1, visible attribution required. Public display requires eligible plan. See `docs/etf_flows.md`. |
| ETF secondary candidate | Farside Investors public table | Manual reconciliation only | No explicit automated reuse licence verified; no scraping or scheduled ingestion. |
| Bitcoin network | mempool.space API | Difficulty/network information and selected public data | Respect documented rate limits; not a substitute for all mining-economics metrics. |
| Macro | FRED API | Selected US macro and rates series | API key required; series may have different owners, frequencies, release lags, and terms. |
| Market reference | Yahoo Finance via yfinance | Possible research-only cross-check | Unofficial wrapper around Yahoo public interfaces; not a guaranteed production API. Review usage terms and reliability before adoption. |

## Explicit exclusions

- CryptoQuant free/basic access must not be assumed to include on-chain endpoints; the reviewed free tier is not sufficient for this platform's planned on-chain requirements.
- No paid-only endpoint, free trial, or provider with unclear billing behaviour is to be activated without explicit user approval.
- No scraping-based production dependency until terms, stability, and failure handling are reviewed.

## Approval checklist per metric

1. Exact metric definition and provider endpoint.
2. Free access confirmed for that endpoint and required history.
3. Quota/rate limit and refresh cadence recorded.
4. License, attribution, and permitted personal/public use checked.
5. Timestamp, timezone, units, revisions, and null semantics understood.
6. Fallback behaviour documented; no fake or silently substituted values.


## Compliance and health monitoring

The source registry is authoritative for operational status and permitted use. Health checks do not grant legal rights. SoSoValue official terms, pricing, documentation, and endpoint reference pages remain fingerprinted every six hours; SoSoValue data ingestion/display is not used. CryptoETF is the selected ETF provider for private non-commercial use under its Free-plan licence, with attribution. Public or commercial use requires a different plan and a fresh rights review. See [Platform API & Downstream Consumer Usage Policy](source_usage_policy.md).

# Data Sources & Free-Tier Policy

## Policy

The platform must remain usable without paid subscriptions. A provider is not approved merely because it has a free signup tier. Confirm endpoint coverage, history depth, quota, rate limits, attribution, licensing, redistribution terms, and whether automatic billing/overages can occur.

Never commit API keys. When a quota is exhausted, stop or defer requests and display the last valid observation with its timestamp and stale status; do not silently switch to an unverified provider.

## Candidate source register

| Domain | Candidate | Intended use | Known limitation / validation task |
|---|---|---|---|
| Market OHLCV | Binance Spot public market data | BTCUSDT candles at 1D, 1W, 1M | Public market-data-only endpoint requires no API key; max 1,000 candles/request. Current API Market Data Terms grant a non-commercial CC BY-NC-SA 4.0 licence; derivatives redistributed from the data must retain that licence. |
| On-chain/network | Coin Metrics Community API | BTC daily AdrActCnt and HashRate | Both metrics are verified as Community-accessible for BTC at 1d frequency (reviewed 2026-12-29). Community subset, history, and rate limits apply; other valuation/holder metrics remain disabled unless separately verified. |
| ETF | SoSoValue API | Spot BTC ETF flow and fund data | Restricted: Free plan prohibits commercial use/redistribution; API Terms also restrict third-party/derived-data sharing, bulk database creation, proxy access, and similar/competitive products without written consent. Only low-frequency availability smoke checks are enabled. ETF data ingestion/display/history collection remains disabled pending written provider clarification. |
| ETF cross-check | Farside Investors public table | Manual reconciliation / operator-supplied CSV parser | Restricted: no explicit public licence/API permission established for automated access, storage, dashboard display, or redistribution. No network fetch or scraping is implemented. See [ETF flow provider contract](etf_flow_provider_contract.md). |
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

The source registry is authoritative for operational status and permitted use. Health checks do not grant legal rights. SoSoValue official terms, pricing, documentation, and endpoint reference pages are fingerprinted every six hours. A detected content change triggers human compliance review; automated hashing does not interpret legal meaning. Only a low-frequency API availability smoke check is enabled; provider data ingestion and display remain disabled pending written clarification of the API Terms' similar/competitive product restriction. See [Platform API & Downstream Consumer Usage Policy](source_usage_policy.md).

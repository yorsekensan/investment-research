# Data Sources & Free-Tier Policy

## Policy
The platform must remain usable without paid subscriptions. Confirm endpoint coverage, history depth, quota, rate limits, attribution, licensing, redistribution terms, and billing behaviour before adopting a provider.

Never commit API keys. When a quota is exhausted, fail closed; do not silently switch to an unverified provider.

## Candidate source register
| Domain | Candidate | Intended use | Known limitation / validation task |
|---|---|---|---|
| Market OHLCV | Binance Spot public market data | BTCUSDT candles at 1D, 1W, 1M | No API key; max 1,000 candles/request. Non-commercial CC BY-NC-SA 4.0 terms apply. |
| On-chain/network | Coin Metrics Community API | BTC daily AdrActCnt and HashRate | Community subset and rate limits apply; other metrics disabled until verified. |
| ETF | SoSoValue API | US spot BTC ETF aggregate flows, cumulative flow, net assets, traded value | Free: 10,000 requests/month, 100 RPM; rolling one-month ETF API history; T+1 nulls; non-commercial/no redistribution, attribution required; API key. |
| ETF cross-check | Farside Investors public table | Manual reconciliation only | Public table useful for cross-checking; automated access/reuse terms require review before scraping. |
| Bitcoin network | mempool.space API | Difficulty/network data | Respect rate limits; not a substitute for all mining metrics. |
| Macro | FRED API | Selected US macro/rates series | API key; series have different owners, frequencies, release lags and terms. |
| Market reference | Yahoo Finance via yfinance | Research-only cross-check candidate | Unofficial wrapper; review usage terms and reliability. |

## Explicit exclusions
- No paid-only endpoint, free trial, or unclear billing dependency without explicit approval.
- No scraping-based production dependency until terms, stability and failure handling are reviewed.
- Do not assume CryptoQuant free/basic includes required on-chain endpoints.

## Approval checklist
1. Exact metric definition and endpoint.
2. Free access and history confirmed.
3. Quota/rate limit and refresh cadence recorded.
4. License, attribution and permitted use checked.
5. Timestamp, timezone, units, revisions and null semantics understood.
6. Failure behaviour documented; no fabricated fallbacks.

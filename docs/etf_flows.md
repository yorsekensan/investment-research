# US Spot BTC ETF Flows — Initial Integration

## Scope
The integration retrieves aggregated daily US spot Bitcoin ETF observations: total_net_inflow (daily net flow, USD), cum_net_inflow (provider-reported cumulative net flow, USD), total_net_assets (aggregate net assets, USD), and total_value_traded (aggregate traded value, USD). Initial scope is BTC + US only; issuer-level breakdowns and BTC holdings are not included.

## Provider and access
- Provider: SoSoValue API, v1 base URL https://openapi.sosovalue.com/openapi/v1.
- Endpoint: GET /etfs/summary-history.
- Parameters: symbol=BTC, country_code=US, limit=30.
- Authentication: x-soso-api-key request header.
- Free plan reviewed 29 December 2026: 10,000 requests/month, 100 requests/minute, no card required.
- Free-plan ETF API history is rolling one month. A 300-row request limit does not extend the one-month ETF history allowance.
- Free plan is non-commercial and does not permit redistribution; attribution to SoSoValue is required.

Configure SOSOVALUE_API_KEY in Streamlit secrets or runtime environment. The app remains usable without a key and displays an inactive state. Never commit keys. Because the free plan prohibits redistribution, do not activate this feed on a publicly accessible dashboard unless SoSoValue confirms that the intended display is permitted or access is restricted.

## T+1 settlement
Flows settle T+1. The newest row can exist before flow and asset fields settle, so those fields may be null. The adapter preserves nulls as NaN. Headline flow values use only rows with non-null total_net_inflow. Null is not zero and must not be interpolated or treated as confirmed flow.

## Definitions and interpretation
- Daily net inflow: net creations/redemptions reported across covered funds; positive is inflow, negative is outflow. Not all spot-market BTC buying/selling.
- Cumulative net inflow: provider-reported cumulative flow since series baseline. Not equal to AUM.
- Total net assets: aggregate fund assets, a stock measure rather than daily flow.
- Total value traded: turnover, never a net-flow proxy.

No universal bullish/bearish threshold is asserted. Interpret persistence, scale relative to AUM, price response and wider liquidity context.

## Refresh and limitations
- Streamlit cache: one hour.
- API history: rolling one month on free tier.
- No durable snapshot storage is introduced in this milestone; hosted local disk is not assumed durable.
- Longer history requires a separate durable storage and scheduled-ingestion milestone.
- Provider data can be revised; the UI displays retrieval time and observation dates.
- Farside is not scraped. It remains a manual cross-check candidate until automated access, reuse and redistribution terms are reviewed.

## Validation
The adapter validates response envelope, dates, required fields, numeric/finite values, unique dates, and non-negative assets/traded value. It retries limited transient failures and fails closed on provider/quota errors. No paid endpoint, automatic upgrade, overage purchase, or silent fallback is configured.

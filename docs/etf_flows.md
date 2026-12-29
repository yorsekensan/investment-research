# US Spot BTC ETF Flows

## Primary provider: CryptoETF API

The initial ETF module uses the CryptoETF REST API for personal, non-commercial research.

- API overview: https://cryptoetf.today/en/api
- API reference: https://docs.cryptoetf.today/
- Terms: https://cryptoetf.today/en/terms
- Base URL: `https://api.cryptoetf.today/v1`
- Flow endpoint: `GET /flows/btc/funds`
- Current fund AUM: `GET /funds?asset=btc`
- Authentication: `Authorization: Bearer <API key>` (or `X-API-Key`)
- Free plan: no card, 60 requests/minute, rolling 30-day ETF history.
- Refresh: daily, T+1; newest day may be revised later that day.
- Source methodology stated by provider: issuer filings and public fund disclosures.

## Usage rights and activation boundary

The provider Terms explicitly permit personal, research, educational and other non-commercial use on the Free plan, with a visible link to CryptoETF next to the data. The Free plan is therefore used only in a private, non-commercial dashboard for the account owner.

Do not enable this Free-plan integration on a publicly accessible dashboard or share the API key. Public display requires an eligible plan; resale, sublicensing, dataset/feed/API redistribution, or a competing data service is not permitted under Free. Re-check the provider's current Terms before changing audience, purpose, storage, or distribution.

Configuration:
- `CRYPTOETF_API_KEY`: API key stored in Streamlit secrets or environment.
- `CRYPTOETF_PRIVATE_USE_ACK=true`: explicit operator acknowledgement that the deployment is private and non-commercial. This flag is not an authentication mechanism and does not make a public deployment private.

The page remains disabled unless both settings are present. Never commit the key.

## Data contract and semantics

- Aggregate and fund-level daily net flows are USD millions.
- Positive means net inflow; negative means net outflow.
- Provider reports BTC fund-flow history for trading days. Fund-level `null` means no reported figure yet; it must remain missing, never be converted to zero.
- Reported zero remains zero.
- Daily flows are not a record of spot-market BTC execution or proof that an issuer bought/sold the exact equivalent amount of BTC.
- Current net assets and BTC held are snapshots, not historical daily AUM.
- Provider Free API history is limited to 30 days. The initial adapter does not create a separate long-term dataset.
- Traded value is not supplied by the selected flow endpoint and is not fabricated or proxied.

## Refresh and failure behaviour

The Streamlit page caches the response for one hour to avoid repeated calls. The provider publishes ETF flows once per trading day, T+1; refreshing more often does not make the source intraday. HTTP errors, malformed responses, duplicate dates, invalid values and missing required structures fail closed. The page displays provider update and retrieval timestamps separately.

## Cross-check and future options

Farside remains a manual cross-check candidate only; no automated scraping is used. SoSoValue remains registered as restricted and is not called by the ETF page. CoinGlass has a capable ETF endpoint but its API starts at a paid Hobbyist tier, so it is not selected for the free-first MVP.

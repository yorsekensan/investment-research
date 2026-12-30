# US Spot BTC ETF Flows

## Primary provider: CryptoETF API

The ETF module uses the CryptoETF REST API for personal, non-commercial research.

- API overview: https://cryptoetf.today/en/api
- API reference: https://docs.cryptoetf.today/
- Terms: https://cryptoetf.today/en/terms
- Base URL: `https://api.cryptoetf.today/v1`
- Flow endpoint: `GET /flows/btc/funds`
- Current fund AUM: `GET /funds?asset=btc`
- Authentication: `Authorization: Bearer <API key>` (or `X-API-Key`)
- Free plan: 60 requests/minute, rolling 30-day ETF history.
- Refresh: daily, T+1; newest day may be revised later that day.

## Usage rights and activation boundary

The provider Terms permit personal, research, educational and other non-commercial use on the Free plan, with visible attribution. The Free plan is used only in a private, non-commercial dashboard for the account owner.

Do not enable this Free-plan integration on a publicly accessible dashboard or share the API key. Public display requires an eligible plan; resale, sublicensing, dataset/feed/API redistribution, or a competing data service is not permitted under Free. Re-check the provider's current Terms before changing audience, purpose, storage, or distribution.

## Secrets

The Streamlit app reads these values from Streamlit Secrets or environment variables:

- `CRYPTOETF_API_KEY`: CryptoETF API key.
- `CRYPTOETF_PRIVATE_USE_ACK=true`: operator acknowledgement of private, non-commercial use. This flag is not access control.
- `GITHUB_APP_ID`: numeric GitHub App ID.
- `GITHUB_APP_INSTALLATION_ID`: numeric installation ID for the app installation on the `yorsekensan` account.
- `GITHUB_APP_PRIVATE_KEY`: complete PEM private key generated for the GitHub App.

### One-time GitHub App setup

1. Open https://github.com/settings/apps/new and create a private GitHub App (for use by this account only).
2. Give it a clear name, for example `btc-intelligence-archive-reader`. A homepage URL can be the main repository URL. Webhooks are not needed; disable **Active**.
3. Under **Repository permissions**, set **Contents: Read-only**. Leave all other permissions at **No access**.
4. Create the app, then note its **App ID** from the app settings page.
5. Open **Generate a private key** and download the PEM file. Keep it private; do not commit it or send it in chat.
6. Use **Install App** and install it on the `yorsekensan` account. Choose **Only select repositories** and select only `btc-intelligence-data`.
7. After installation, open the installation settings page. Its URL ends with the numeric installation ID (the number after `/settings/installations/`).
8. Add the three values to Streamlit Cloud **Secrets**. Store the full PEM contents as a multiline TOML string:

```toml
GITHUB_APP_ID = "123456"
GITHUB_APP_INSTALLATION_ID = "12345678"
GITHUB_APP_PRIVATE_KEY = """-----BEGIN RSA PRIVATE KEY-----
paste the complete PEM contents here
-----END RSA PRIVATE KEY-----"""
```

The example numbers and key above are placeholders, not real credentials. Never paste the private key into chat, source code, GitHub commits, or an issue.

The app signs a short-lived GitHub App JWT and exchanges it for an installation access token. The installation token is cached for 50 minutes (GitHub tokens expire after one hour), then renewed automatically. The private key is the long-lived credential and should be rotated if exposed or according to your security practice. No personal access token is required.

After the App is working, remove the old `BTC_ARCHIVE_GITHUB_TOKEN` secret from Streamlit Cloud. If GitHub App credentials are missing or invalid, the ETF page falls back to the live API's rolling 30-day window and explains that the archive is unavailable.

## Private historical archive

The private repository `yorsekensan/btc-intelligence-data` stores JSONL records produced by the scheduled CryptoETF collector. The app downloads the private repository archive through GitHub's API and parses only:

- `data/cryptoetf/btc_fund_flows/*.jsonl`
- `data/cryptoetf/btc_fund_aum/*.jsonl`

The reader has a 25 MiB archive-size limit and a 5 MiB per-file limit. It does not clone the repository, write the token to disk, or expose archive contents through a separate API. Streamlit caches the result for one hour.

When multiple archived records exist for a reporting date, the latest retrieval timestamp wins. Live API observations take precedence over archived observations for matching dates. The merge is by reporting date (and ticker for fund-level flows), so the same observation is not counted twice.

## Data contract and interpretation

- Aggregate and fund-level daily net flows are USD millions.
- Positive means net inflow; negative means net outflow.
- Null means no reported figure; it remains missing. Reported zero remains zero.
- Daily flows are not a record of spot-market BTC execution or proof that an issuer bought/sold the exact equivalent amount of BTC.
- Current net assets and BTC held are snapshots, not daily flows.
- Historical AUM is plotted only for snapshots actually present in the private archive. No synthetic backfill is created.
- Cumulative flow begins at the earliest available archived observation, not at ETF launch unless the archive truly contains that full history.
- Traded value is not supplied by the selected endpoint and is not fabricated or proxied.

## Refresh and failure behaviour

The live API and private archive are cached for one hour in Streamlit. Provider flow data is daily, T+1; refreshing more often does not make the source intraday. If the private token is missing or access fails, the page clearly falls back to the live API window. Invalid archive structures fail closed; no alternate provider or synthetic values are substituted.

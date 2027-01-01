# Streamlit Module Setup Guide

This guide configures the Macro, Mining, and ETF Flows modules in the deployed Streamlit app.

## 1. Open the app settings

1. Open the app in Streamlit Community Cloud.
2. Open **Manage app**.
3. Open **Settings** → **Secrets**.
4. Add the entries below in TOML format, then save/reboot the app if Streamlit does not restart automatically.

Do not paste API keys or private keys into GitHub source files, issues, pull requests, or ChatGPT.

## 2. Macro & Liquidity (FRED)

### Create a free FRED API key
1. Open https://fred.stlouisfed.org/docs/api/api_key.html
2. Sign in or create a FRED account.
3. Request an API key and copy it.
4. Add this to Streamlit Secrets:

```toml
FRED_API_KEY = "paste-your-fred-api-key-here"
```

The Macro page then loads the configured series independently. The current page uses:
- WALCL — Federal Reserve total assets (weekly).
- WRESBAL — Reserve balances with Federal Reserve Banks (weekly).
- DGS10 — 10-year Treasury constant maturity rate (daily).
- DTWEXBGS — broad trade-weighted US dollar index (daily).

If the page reports an authentication error, check the key for missing characters and confirm it was saved in the deployed app's Secrets.

## 3. Mining

No API key or secret is required.

The Mining page uses the public mempool.space REST API for:
- Estimated network hashrate history and current hashrate.
- Bitcoin difficulty adjustment history and current difficulty.

Open **Mining**, choose the history window, and press **Refresh mining data** if needed. If it is unavailable, retry later; the public endpoint may be temporarily unavailable. The page must show an explicit error rather than invent or carry forward observations.

## 4. ETF Flows (CryptoETF)

### API key
1. Open https://cryptoetf.today/en/api and obtain the API key for your account.
2. Add it to Streamlit Secrets:

```toml
CRYPTOETF_API_KEY = "paste-your-cryptoetf-api-key-here"
```

### Provider plan setting
The app is currently public. Set the plan value to match the plan actually active on your CryptoETF account:

```toml
CRYPTOETF_PLAN = "builder"
```

Use `builder` only if the account really has Builder access for public display; use `commercial` or `enterprise` only if that is the actual plan. Do not set a higher plan label to bypass provider restrictions. If you have Free only, keep the app private and use the API only within the Free plan's allowed personal-use scope.

### Optional: historical archive
The live API provides a rolling window. The private GitHub archive extends history. It requires the GitHub App credentials in Streamlit Secrets:

```toml
GITHUB_APP_ID = "your-github-app-id"
GITHUB_APP_INSTALLATION_ID = "your-installation-id"
GITHUB_APP_PRIVATE_KEY = """
-----BEGIN RSA PRIVATE KEY-----
paste-the-complete-private-key-here
-----END RSA PRIVATE KEY-----
"""
```

Keep the private key exactly as downloaded, including the BEGIN/END lines. These credentials should already exist from the earlier GitHub App setup; do not create a new key unless the existing one has been revoked or rotated.

The archive collector also needs `CRYPTOETF_API_KEY` configured as a GitHub Actions repository secret for the scheduled archive workflow. This is separate from Streamlit Secrets. Do not place the private key in GitHub Actions secrets unless a workflow explicitly requires it.

If GitHub App credentials are missing or archive access fails, the page should still show the live provider window and clearly mark the archive as unavailable.

## 5. Expected status after setup

| Module | Expected result | Required setup |
|---|---|---|
| Macro & Liquidity | Charts and latest observations for the configured FRED series | `FRED_API_KEY` |
| Mining | Hashrate and difficulty charts; no API key prompt | None |
| ETF Flows | Aggregate daily flows, fund detail and current assets | `CRYPTOETF_API_KEY` plus a plan that permits the app's visibility |
| ETF historical archive | Longer flow history and archived AUM snapshots | GitHub App credentials and a working archive |

## 6. Quick troubleshooting

- **Macro says key not configured:** confirm `FRED_API_KEY` is in the correct Streamlit app's Secrets, not only in GitHub.
- **Macro authentication error:** verify the FRED key and save/reboot the app.
- **Mining unavailable:** retry later; check whether mempool.space is reachable. No key is expected.
- **ETF says key not configured:** confirm `CRYPTOETF_API_KEY` is in Streamlit Secrets.
- **ETF says plan does not permit public display:** use the correct CryptoETF plan for public display, or make the Streamlit app private if remaining on the Free plan.
- **ETF archive unavailable:** verify all three GitHub App values and that the GitHub App installation has access to the private archive repository. The live ETF view should remain separate from archive availability.

After saving Secrets, open each page in the deployed app and confirm it shows actual observation dates, retrieval timestamps, and source labels. A successful page load alone is not proof that the underlying data is current.

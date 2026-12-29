# BTC On-chain / Network Metrics — Initial Community Integration

## Scope

The first on-chain data milestone connects two daily Bitcoin network metrics from Coin Metrics Community API:

- AdrActCnt — Active Addresses.
- HashRate — Mean Hash Rate.

These are network-activity and mining/network-security observations. They are not valuation metrics and do not directly measure investor demand, unique people, miner profitability, or price direction.

## Provider access and coverage

- API root: https://community-api.coinmetrics.io/v4
- Endpoint: /timeseries/asset-metrics
- Asset: btc
- Frequency: 1d
- Authentication: no API key for Community API endpoints.
- Rate limit: 10 requests per 6-second sliding window per IP.
- Community data is a subset of the provider's paid data and is offered under Creative Commons community terms.
- BTC coverage reviewed 29 December 2026. AdrActCnt and HashRate are listed as Community-accessible at daily frequency. Coverage can change; verify before adding further metrics.

The adapter deliberately allowlists only these two metric identifiers. Metrics such as MVRV, MVRV Z-Score, Realized Price, NUPL, SOPR, exchange reserves, and holder cohorts are not enabled by this integration. Do not infer free access from their presence in provider documentation.

## Metric methodology

### AdrActCnt — Active Addresses

Coin Metrics defines this as the count of unique addresses active as an originator or recipient of a ledger change during the interval.

- Unit: addresses per day.
- Interpretation: a measure of address-level network activity.
- Not equivalent to: unique people, users, wallets, investors, or demand.
- Important caveats: one entity may control many addresses; batching, exchange wallet operations, change outputs, and protocol behaviour can alter counts.
- Thresholds: no universal bullish/bearish cutoff. Compare historical trends and cross-check with transaction count, fees, exchange activity, and market context.

### HashRate — Mean Hash Rate

Coin Metrics defines this as the mean rate at which miners solve hashes during the interval.

- Provider unit: hashes per second (H/s).
- Dashboard display: exahashes per second (EH/s), calculated as H/s divided by 10^18.
- Interpretation: estimated computational work rate supporting the network.
- Not equivalent to: miner revenue, profitability, or a direct price signal.
- Important caveats: estimates and provider methodology may differ; changes should be read with difficulty, block production, fees, issuance, and mining economics.
- Thresholds: no universal bullish/bearish cutoff. Trend and regime context matter more than a fixed number.

## Data contract and quality

The adapter preserves:
- Asset and metric identifiers.
- Daily UTC observation timestamp.
- Numeric metric values; nulls remain NaN.
- Provider, endpoint, frequency, and retrieval timestamp.
- Latest observation timestamp, separate from retrieval time.

The adapter rejects malformed rows, unexpected assets, duplicate timestamps, non-numeric/non-finite values, unsupported metric requests, and empty provider responses. It uses a bounded latest-history request and does not automatically follow arbitrary pagination URLs.

## Refresh and limitations

- Streamlit cache: six hours.
- Provider limit: 10 requests per 6 seconds per IP; the current page makes one request per cache refresh.
- Requested history: up to 730 daily observations, subject to provider availability.
- Community access may have a different history/metric set from paid products.
- No persistent historical snapshot store is introduced here. Hosted local disk must not be treated as durable.
- A latest daily observation may be delayed or revised; the UI displays the observation timestamp and retrieval timestamp separately.

## Next validation steps

1. Validate live API availability in the deployed Streamlit environment.
2. Confirm real-world latest-observation lag over multiple days.
3. Add historical revision tracking only after durable storage is selected.
4. Add valuation/holder metrics only when each metric's community access and licence are confirmed.

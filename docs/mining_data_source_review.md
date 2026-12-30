# Mining data source review

Review date: 2026-12-30

## Selected for the first release

### Coin Metrics Community — daily BTC HashRate

- Existing adapter: data_providers/coinmetrics_community.py
- Metric: HashRate
- Frequency: daily
- Use: personal research dashboard, with source attribution and a visible observation timestamp.
- The application describes this as an estimated network hash rate, not a direct measurement of miner hardware.
- Community API documentation states that Community data is available without an API key under a Creative Commons license and is non-commercial. Rate limit documented by Coin Metrics: 10 requests per 6 seconds per IP.
- References:
  - https://coverage.coinmetrics.io/asset-metrics/HashRate
  - https://github.com/coinmetrics/product-docs/blob/master/docs/packages/coin-metrics-community-data.md
  - https://github.com/coinmetrics/product-docs/blob/master/docs/access-our-data/api/README.md

## Not selected yet

### Coin Metrics DiffMean / DiffLast

The current Coin Metrics coverage catalogue lists BTC DiffMean and DiffLast under Pro coverage, not Community coverage. Do not request these through the Community adapter or silently substitute a paid metric.

- https://coverage.coinmetrics.io/asset-metrics/DiffMean
- https://coverage.coinmetrics.io/asset-metrics/DiffLast

### Mempool.space REST API

The REST documentation exposes network hashrate and difficulty-adjustment endpoints and warns that rate limits apply; repeated overuse can result in an IP ban. The reviewed public REST documentation does not itself provide a clear data-retention or downstream reuse grant. Keep it as a candidate for a written permission request, not an archive source.

- https://mempool.space/docs/api/rest
- https://mempool.space/terms-of-service

### Blockchain.com Charts API

The provider exposes historical difficulty and hashrate chart data. Its API terms restrict copying, storage and caching except for purposes expressly allowed by the agreement, and define private display narrowly. It is not selected for a historical archive or dashboard integration without a use-specific agreement.

- https://www.blockchain.com/explorer/docs
- https://www.blockchain.com/legal/api-terms

### Bitcoin Core RPC

Bitcoin Core provides protocol-native difficulty and block-header information through RPC methods such as getdifficulty and getblockheader. This is the cleanest source-of-truth path when operating our own node, but it is not a hosted free API. Revisit if a self-hosted node becomes practical.

- https://bitcoincore.org/en/doc/31.0.0/rpc/blockchain/getdifficulty/
- https://bitcoincore.org/en/doc/31.0.0/rpc/blockchain/getblockheader/

## Current scope

- Show daily estimated network HashRate from Coin Metrics Community.
- Keep network difficulty, adjustment history, hashprice, miner revenue, Puell Multiple and miner reserves unavailable until both coverage and usage rights are confirmed.
- Never derive miner profitability from HashRate alone.
- Do not archive data from an API merely because the endpoint is publicly reachable.

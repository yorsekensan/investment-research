# BTC Halving Cycle & Strategy Validation

## Scope

The first validation lab uses Coin Metrics Community API `PriceUSD` daily reference closes to build a long-history BTC series. Coin Metrics documents daily PriceUSD coverage from 2010-07-18 and defines it as a USD-denominated closing price. The app displays actual returned coverage and does not fabricate missing dates.

## Halving boundaries

- 2012-11-28
- 2016-07-09
- 2020-05-11
- 2024-04-20

A post-halving cycle runs from one halving date up to (but not including) the next halving date. Each halving also has a separate 365-day pre-halving observation window. The 2024 post-halving cycle is explicitly incomplete. Data before the first pre-halving window is retained as indicator warm-up but is not assigned to a halving study window.

## Signal rules (initial research baseline)

- Bull regime: close above MA200 and MA50 above MA200.
- Bear regime: close below MA200 and MA50 below MA200.
- Neutral: all other conditions.
- BUY: Bull + EMA13 above EMA21 + Stoch RSI %K crosses upward through 20.
- REDUCE: Bear + EMA13 below EMA21 + Stoch RSI %K crosses downward through 80.
- WAIT: otherwise.

These rules are transparent baseline hypotheses, not optimized parameters or recommendations.

## Cycle phase grouping

- Pre-halving: days -365 to -1.
- Post-halving: days 0 to 364.
- Expansion: days 365 to 899.
- Late cycle: day 900 onward until the next halving.

These are transparent descriptive buckets, not claims that every cycle follows identical phases.

## Outcome measurement

Signal outcomes use the next daily observation as the earliest evaluation starting point. Forward horizons are 30, 90 and 180 daily observations. Every table includes sample counts. A positive forward return is a favourable BUY outcome; for REDUCE, a negative forward return indicates avoided downside, so both average return and positive-return frequency are shown to avoid ambiguous success labels.

## Limitations

- PriceUSD is a daily USD reference close, not exchange OHLCV. No intraday execution, fee, slippage, tax, sizing or portfolio simulation is claimed.
- Current version validates price/technical signals only. ETF flows, FRED macro, on-chain and mining metrics are not joined until point-in-time historical coverage and release timestamps are proven.
- Coin Metrics may revise or extend historical observations. The current endpoint does not provide a historical vintage snapshot in this implementation.
- Cycle phase buckets (0–364, 365–899, 900+ days after halving) are descriptive grouping conventions, not universal market phases.
- This is not investment advice and historical outcomes do not guarantee future results.

## Attribution

Price data: Coin Metrics Community API, metric `PriceUSD`, daily frequency. See https://docs.coinmetrics.io/asset-metrics/market/priceusd and https://coinmetrics.io/community-network-data/.


## Stochastic RSI parameter standard

The platform's Stochastic RSI configuration is RSI length 14, stochastic lookback 5, %K smoothing 3, and %D smoothing 3 (14,5,3,3). RSI uses Wilder smoothing. Both %K and %D use simple moving-average smoothing. The first fully smoothed %D value requires 23 completed daily observations (zero-based row index 22). Historical results produced with the former 5/5/3/3 settings are not directly comparable and must be recalculated before interpretation.

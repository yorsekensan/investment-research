# BTC Market Data Pipeline — Initial Spot OHLCV

## Scope

This milestone connects the technical indicator engine to a free public market-data source for BTC spot OHLCV. It supports only the research chart intervals 1D, 1W, and 1M. It does not introduce intraday trading views, signals, order execution, accounts, or paid services.

## Provider

- Provider: Binance Spot public market data.
- Symbol: BTCUSDT.
- Endpoint: `https://data-api.binance.vision/api/v3/klines`.
- Server clock: `https://data-api.binance.vision/api/v3/time`.
- Authentication: none; API key is not required for public market-data-only endpoints.
- Intervals: 1d, 1w, 1M.
- Request limit: up to 1,000 candles per request.
- Price unit: USDT per BTC; this is an exchange-specific USDT market, not a USD composite index.
- Volume unit: BTC base-asset volume.

The Binance API Market Data Terms (version 1.0, updated 4 December 2026) provide access free of charge under a non-commercial CC BY-NC-SA 4.0 licence. Non-commercial research and educational use are permitted. If a derivative work based on these datasets is redistributed, it must carry the same CC BY-NC-SA 4.0 licence and appropriate Binance attribution. Commercial use requires a separate written licence. These terms may change; re-check them before changing the product's distribution or business model.

## Normalization and candle policy

The adapter:
1. Retrieves provider server time to avoid relying only on the application host clock.
2. Requests the latest bounded history for the selected interval.
3. Converts millisecond timestamps to UTC.
4. Normalizes OHLC prices and base-asset volume to numeric values.
5. Marks a candle closed only when its provider close timestamp is earlier than provider server time.
6. Keeps the forming candle explicitly marked `is_closed=False`; the technical engine filters it out.
7. Rejects malformed payloads and provider failures instead of fabricating values.

The technical engine remains the single calculation authority. It validates normalized OHLCV and calculates indicators only from completed candles.

## History depth

The initial adapter requests up to 1,000 latest candles per interval. This is enough to calculate MA 200 on daily and weekly data when the returned history is complete and valid. It does not guarantee MA 200 availability on monthly data; that requires 200 completed monthly candles. The UI must show unavailable when history is insufficient.

## Reliability

- Request timeout: 12 seconds.
- Limited retry for transient HTTP errors and rate limiting.
- Five-minute Streamlit cache to avoid unnecessary repeated requests.
- Provider source, symbol, interval, retrieval time, and provider server time are shown with the chart.
- If retrieval fails, show an explicit unavailable/error state; never show cached data as live without its timestamp.

## Known limitations

- Binance BTCUSDT is one exchange/quote-market view, not a consolidated market benchmark.
- USDT can trade at a premium/discount to USD.
- Exchange maintenance, endpoint restrictions, provider corrections, or rate limiting can interrupt updates.
- No durable historical snapshot store is added in this milestone; hosted Streamlit local disk must not be treated as persistent storage.
- The provider disclaims completeness, accuracy, and uninterrupted availability. No source should be treated as infallible.

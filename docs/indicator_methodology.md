# Indicator Methodology Standard

Every indicator shown in the platform must document:

1. **What is it?** Plain-language definition.
2. **What does it measure?** The underlying market, network, or economic behaviour.
3. **How is it calculated?** Formula, inputs, lookback, smoothing, units, and implementation choices.
4. **How should it be read?** Contextual interpretation, including false positives and counter-signals.
5. **What ranges matter?** Thresholds only where historically or methodologically justified. State when no universal threshold exists.
6. **Historical context.** Relevant regimes, sample limitations, and whether the relationship is stable.
7. **Current interpretation.** Only after validated current data is available; include observation date and freshness.
8. **Limitations.** Provider quality, publication lag, revisions, survivorship, and model risk.

## Evidence taxonomy

- **Fact:** directly sourced observation.
- **Derived metric:** reproducible calculation from cited inputs.
- **Interpretation:** reasoned reading of facts and metrics.
- **Hypothesis:** plausible explanation or scenario that is not established fact.

Do not blend these categories in a single unexplained score.

## Chart timeframes

This is a research platform, not an intraday trading terminal. The technical chart focuses on:
- **1D** — daily
- **1W** — weekly
- **1M** — monthly

Intraday intervals are intentionally excluded. All indicator lookbacks are measured in **bars/candles**, not fixed calendar days. For example, MA 200 on a daily chart represents 200 daily candles, while MA 200 on a monthly chart represents 200 monthly candles. Changing chart timeframe changes the analytical horizon without changing the configured indicator length.

Only completed candles are used for confirmed indicator readings. The currently forming candle must not silently alter confirmed signals. Provider-specific candle boundaries and UTC handling must be normalized. The source adapter is responsible for producing consistent timeframe candles; the calculation engine does not resample source data.

## Technical indicator parameters and calculation policy

- MA 50 and MA 200: arithmetic mean of the latest 50 or 200 completed closes; display label remains **MA**.
- EMA 13 and EMA 21: exponential moving average seeded with the simple average of the first N closes, then updated recursively with alpha = 2 / (N + 1).
- Stochastic RSI: Wilder RSI length 14; stochastic lookback 5; %K is a 3-bar simple average of raw Stoch RSI; %D is a 3-bar simple average of %K. Values are on a 0–100 scale.

For Wilder RSI(14), the first average gain/loss is the arithmetic mean of the first 14 close-to-close changes. Subsequent averages use Wilder's recursive smoothing. Subsequent averages use Wilder's recursive smoothing. If gains and losses are both zero, RSI is 50; if losses are zero and gains are positive, RSI is 100; if gains are zero and losses are positive, RSI is 0.

When the RSI high-low range over the stochastic lookback is zero, raw Stoch RSI is mathematically undefined and remains unavailable (NaN), rather than being forced to 0 or 50. Insufficient history also remains unavailable. No forward-fill or synthetic warm-up values are permitted.

A monthly MA 200 requires 200 completed monthly observations. If the provider does not supply enough valid history, the value must be shown as unavailable rather than approximated.

## Threshold discipline

Common charting conventions are not proof of predictive power. For example, Stochastic RSI zones 0–20 and 80–100 are descriptive conventions; they can persist during strong trends and must not be treated as automatic buy/sell instructions. Thresholds should be tested across Bitcoin market regimes and documented with sample period and caveats.


## Stochastic RSI (14,5,3,3)

The platform standard is Wilder RSI length 14, stochastic lookback 5, %K simple moving-average smoothing 3, and %D simple moving-average smoothing 3. The earliest possible fully smoothed %D value is on the 23rd completed candle (zero-based row index 22), provided the stochastic RSI range is non-zero; a flat RSI range remains mathematically undefined. Values from the former RSI-5 configuration are not comparable; recalculate historical signals using this standard.

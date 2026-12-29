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

The technical chart offers exchange-style intervals:
- 15m, 30m
- 1h, 2h, 4h, 6h, 8h, 12h
- 1D, 3D, 1W, 1M

All lookbacks are measured in **bars/candles**, not fixed calendar days. For example, MA 200 on a 15-minute chart covers 200 completed 15-minute candles, while MA 200 on a monthly chart covers 200 completed monthly candles. Changing chart timeframe therefore changes the analytical horizon without changing the indicator's configured length.

Only completed candles are used for confirmed indicator readings. The current, still-forming candle may be displayed as market information later, but must not silently alter confirmed signals. Provider-specific candle boundaries and UTC handling must be normalized.

## Technical indicator parameters

- MA 50 and MA 200
- EMA 13 and EMA 21
- Stochastic RSI: RSI length 5, Stochastic lookback 5, %K smoothing 3, %D smoothing 3

The label **MA** is used in the interface. Its precise averaging variant must be implemented consistently and documented in code before publishing calculated values. EMA remains explicitly exponential.

## Threshold discipline

Common charting conventions are not proof of predictive power. For example, Stochastic RSI zones 0–20 and 80–100 are descriptive conventions; they can persist during strong trends and must not be treated as automatic buy/sell instructions. Thresholds should be tested across Bitcoin market regimes and documented with sample period and caveats.

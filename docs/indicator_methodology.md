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

This is a research platform, not an intraday trading terminal. The technical chart therefore focuses on higher timeframes:
- **1D** — daily
- **3D** — three-day
- **1W** — weekly
- **1M** — monthly

Intraday intervals are intentionally excluded. All indicator lookbacks are measured in **bars/candles**, not fixed calendar days. For example, MA 200 on a daily chart represents 200 daily candles, while MA 200 on a monthly chart represents 200 monthly candles. Changing chart timeframe changes the analytical horizon without changing the configured indicator length.

Only completed candles are used for confirmed indicator readings. The currently forming candle must not silently alter confirmed signals. Provider-specific candle boundaries and UTC handling must be normalized.

## Technical indicator parameters

- MA 50 and MA 200
- EMA 13 and EMA 21
- Stochastic RSI: RSI length 5, Stochastic lookback 5, %K smoothing 3, %D smoothing 3

The interface label **MA** uses a simple arithmetic moving-average calculation (SMA calculation) but is displayed as **MA 50 / MA 200**, as requested. EMA remains explicitly exponential.

A monthly MA 200 requires 200 monthly observations plus any required warm-up history. If a provider does not supply enough valid history, the value must be shown as unavailable rather than approximated.

## Threshold discipline

Common charting conventions are not proof of predictive power. For example, Stochastic RSI zones 0–20 and 80–100 are descriptive conventions; they can persist during strong trends and must not be treated as automatic buy/sell instructions. Thresholds should be tested across Bitcoin market regimes and documented with sample period and caveats.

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

## Technical indicator defaults

The configured user-selected parameters are:
- SMA 50 and SMA 200
- EMA 13 and EMA 21
- Stochastic RSI (RSI length 5, %K smoothing 3, %D smoothing 3)

The timeframe is provisionally configured as daily (1d), pending explicit confirmation. Only completed candles should be used for daily signals. The Stochastic RSI implementation must specify RSI calculation method, stochastic lookback, smoothing method, and warm-up policy before results are published.

## Threshold discipline

Common charting conventions are not proof of predictive power. For example, Stochastic RSI zones 0–20 and 80–100 are descriptive conventions; they can persist during strong trends and must not be treated as automatic buy/sell instructions. Thresholds should be tested across Bitcoin market regimes and documented with sample period and caveats.

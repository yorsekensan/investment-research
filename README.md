# BTC Intelligence Platform

> **Bicara berdasarkan data, fakta, dan angka.**  
> *No hype. No unsupported assumptions. No misleading signals.*

A personal Bitcoin research platform. The initial product scope is Bitcoin only. It is designed to combine market structure, technical analysis, institutional demand, on-chain valuation, mining economics, holder behaviour, and macro liquidity into a transparent research workflow.

## Product principles

1. **Evidence before interpretation.** Raw observations, calculated indicators, interpretations, and hypotheses must remain distinguishable.
2. **Traceable data.** Every displayed observation should carry its source, timestamp, unit, and relevant methodology.
3. **No fabricated completeness.** Missing, unsupported, delayed, or stale data is labelled accordingly. No synthetic values or inferred live readings.
4. **Context over simplistic signals.** Thresholds require historical or methodological justification. Not every metric has a universal bullish/bearish cutoff.
5. **Free-first.** Prefer public/free sources. No paid API, trial, or auto-upgrade dependency is permitted without explicit approval.
6. **Reproducible calculations.** Indicator parameters and calculation definitions belong in version-controlled configuration and documentation.

## Research modules

| Module | Intended coverage | Initial status |
|---|---|---|
| Technical | MA 50/200, EMA 13/21, Stochastic RSI 5,3,3 | Live market-data integration |
| ETF flows | Daily aggregate and fund-level net flows; cumulative flows; historical AUM snapshots | CryptoETF API + private historical archive (private non-commercial Free-plan use) |
| On-chain / network | Daily active addresses and mean hash rate; valuation/holder metrics evaluated separately | Initial community data integration |
| Mining | Hashrate, difficulty, hashprice, miner revenue, Puell Multiple | Source evaluation |
| Holder & exchange | Exchange reserves/netflows, LTH/STH, accumulation and distribution | Source evaluation |
| Macro & liquidity | DXY, yields, Fed/liquidity series, equity risk context | Source evaluation |
| Research | Evidence-led synthesis, scenarios, uncertainty, and source log | Framework |

A module is not considered live merely because its page exists. Each metric must pass source, licensing, freshness, and validation checks first.

## Architecture

The application starts as a **modular monolith**:
- Streamlit presentation layer
- Provider adapters for external data
- Validation and canonical data contracts
- Indicator/research modules
- Local analytical storage where persistence is appropriate

No microservices, paid infrastructure, or unnecessary backend framework at this stage. Scheduled ingestion and notifications are later milestones, not assumed capabilities of the current app.

## Local development

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

The app starts without API secrets. Private ETF flow research requires a free CryptoETF API key, a private-use acknowledgement, and (for history beyond the provider's rolling 30-day window) GitHub App credentials for the private archive; see [ETF flow methodology](docs/etf_flows.md).

## Documentation

- [Architecture](docs/architecture.md)
- [Data sources and access policy](docs/data_sources.md)
- [Indicator methodology standard](docs/indicator_methodology.md)
- [Indicator configuration](config/indicators.yaml)
- [On-chain network metrics](docs/onchain_network_metrics.md)
- [ETF flow methodology](docs/etf_flows.md)

## Roadmap

1. Establish application and data contracts.
2. Implement and test the technical indicator engine.
3. Integrate and validate free market/ETF/macro sources.
4. Add on-chain and mining metrics only where free access and usage rights are defensible.
5. Build historical storage, scheduled refresh, alerts, and mobile delivery after the data foundation is reliable.

## Disclaimer

This is a personal research and educational tool, not investment advice or an execution system. Indicators can fail, providers can revise data, and historical relationships do not guarantee future outcomes.

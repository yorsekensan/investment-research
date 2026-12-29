# BTC Intelligence Platform

> **Bicara berdasarkan data, fakta, dan angka.**  
> *No hype. No unsupported assumptions. No misleading signals.*

A personal Bitcoin research platform focused on transparent market, technical, institutional, on-chain, mining and macro research.

## Product principles
1. Evidence before interpretation: raw observations, calculations, interpretations and hypotheses remain distinct.
2. Traceable data: every observation carries source, timestamp, unit and methodology.
3. No fabricated completeness: missing, unsupported, delayed or stale data is labelled.
4. Context over simplistic signals: thresholds require historical or methodological justification.
5. Free-first: no paid API, trial or auto-upgrade without explicit approval.
6. Reproducible calculations: parameters and methodology are version-controlled.

## Research modules
| Module | Coverage | Status |
|---|---|---|
| Technical | MA 50/200, EMA 13/21, Stochastic RSI 5,3,3 | Live market-data integration |
| ETF flows | US spot BTC ETF daily net flows, cumulative flow, net assets, traded value | SoSoValue integration; free API key required |
| On-chain/network | Daily active addresses and mean hash rate | Initial Community integration |
| Mining | Hashrate, difficulty, hashprice, miner revenue, Puell Multiple | Source evaluation |
| Holder/exchange | Exchange reserves/netflows, LTH/STH | Source evaluation |
| Macro/liquidity | DXY, yields, Fed/liquidity series | Source evaluation |
| Research | Evidence-led synthesis and scenarios | Framework |

A page is not considered live until its source, licensing, freshness and validation pass.

## Architecture
Modular monolith: Streamlit presentation, provider adapters, validation contracts, analytics, research and storage. No unnecessary microservices or paid infrastructure.

## Local development
\`\`\`bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
\`\`\`
The app starts without API secrets. ETF flow retrieval requires a free SoSoValue API key in Streamlit secrets or SOSOVALUE_API_KEY environment variable.

## Documentation
- Architecture: docs/architecture.md
- Data sources: docs/data_sources.md
- Indicator methodology: docs/indicator_methodology.md
- Indicator config: config/indicators.yaml
- On-chain network metrics: docs/onchain_network_metrics.md
- ETF flows: docs/etf_flows.md

## Roadmap
1. Application and data contracts.
2. Technical indicator engine.
3. Free market, ETF and macro integrations.
4. On-chain and mining metrics with verified access/rights.
5. Durable history, scheduled refresh, alerts and mobile delivery.

## Disclaimer
Personal research and education only, not investment advice or execution. Indicators can fail, providers can revise data, and historical relationships do not guarantee future outcomes.

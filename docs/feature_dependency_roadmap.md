# BTC Intelligence Terminal — Feature Dependency & Delivery Sequence

This roadmap records the integration order and actual coupling between modules so unrelated features do not need to ship together.

## 1. Architecture boundaries

The Streamlit app uses independent pages consuming shared provider and analytics modules. Pages should not depend on another page's execution.

| Module | Page | Direct dependencies | Independent release? |
|---|---|---|---|
| App shell / navigation | `app.py` | Streamlit, shared theme | Yes; navigation must reference an existing page |
| Shared UI | `ui_theme.py` | Streamlit CSS/theme | Yes; global visual impact requires cross-page smoke tests |
| Technical | `pages/technical.py` | Binance Spot adapter, `analytics/technical.py`, `config/indicators.yaml` | Yes, once adapter/calculation contract is stable |
| ETF Flows | `pages/etf.py` | CryptoETF adapter, private-use gate; optional GitHub App auth + private archive | Yes; live API can operate without archive |
| On-chain | `pages/onchain.py` | Coin Metrics Community adapter, AdrActCnt coverage | Yes; does not require Mining page |
| Mining | `pages/mining.py` | Coin Metrics Community adapter, HashRate coverage | Yes; does not require On-chain page |
| Macro & Liquidity | `pages/macro.py` | Independently selected macro providers, units, calendars and methodology | Yes |
| Research Notes | `pages/research.py` | Research-note schema/storage | Yes |
| Source health | Overview + monitor workflow | Provider health probes, registry, health-state contract | Separate operational layer; health is not data-use permission |
| Notifications | Future alert workflow | Stable metric contracts, freshness rules, signal definitions and delivery credentials | Later phase, after data/signal pipeline stabilizes |

## 2. Non-negotiable integration contracts

Before a provider or metric is exposed, its adapter must define provider, endpoint, asset, frequency, unit and field definitions; observation time separately from retrieval time; null/error behaviour; freshness metadata; attribution, permitted purpose, retention/cache limits and audience; and tests for parsing, schema drift, timestamps, empty responses and failures.

Source access belongs in `data_providers/`; calculations in `analytics/`; provider/indicator configuration in `config/`; pages consume normalized adapter outputs rather than calling providers directly.

## 3. Delivery sequence

### Phase 0 — Foundation and release safety
1. Keep the app BTC-only and navigation shell stable.
2. Maintain CI/unit tests and shared freshness/error conventions.
3. Keep provider registry and source-usage policy aligned with active code.
4. Use separate, scoped PRs; shared contract changes may be prerequisite PRs.

Exit: CI passes; no page relies on another page's execution; source and timestamp metadata are explicit.

### Phase 1 — Core market and technical analysis
1. Binance Spot adapter and normalized OHLCV contract.
2. Technical calculations and indicator configuration (MA 50/200, EMA 13/21, Stoch RSI 5/3/3).
3. Technical page and chart UX.
4. Completed-candle tests and timeframe validation.

Dependency: steps 1–2 must be stable before page enhancements. ETF, On-chain, Mining and Macro are not dependencies.

### Phase 2 — Institutional flows (ETF)
1. CryptoETF.today live API adapter and terms/attribution controls.
2. Private-use gate and Streamlit app-level access configuration.
3. ETF page using live rolling data.
4. GitHub App authentication for private archive.
5. Archive collector and historical merge/AUM view.
6. Archive coverage, freshness and fallback tests.

Dependency: steps 1–3 can be delivered without the private archive. Steps 4–6 are additive and must not block live ETF flows. SoSoValue is not an active data provider; only public legal-document monitoring remains. Farside is not active.

### Phase 3 — Network fundamentals
1. Coin Metrics Community adapter and metric coverage registry.
2. On-chain Active Addresses page.
3. Mining HashRate page.
4. Difficulty and mining-economics metrics only after independent source-rights and methodology review.

Dependency: steps 2 and 3 share the adapter but are independent consumers. HashRate does not imply profitability; difficulty, hashprice, miner revenue and reserves must not be inferred from it.

### Phase 4 — Macro & liquidity
1. Select each series independently based on rights, cadence and historical coverage.
2. Normalize units, frequency, release dates and revisions.
3. Build macro page and contextual interpretation.
4. Add overlays only after series alignment is tested.

Dependency: independent of ETF, On-chain and Mining. Do not introduce macro regime labels before inputs and methodology are documented.

### Phase 5 — Research workflow and UX consolidation
1. Research notes / evidence log.
2. Overview dashboard composition from existing module outputs.
3. Shared filters/date controls only where semantics match.
4. Mobile/tablet accessibility, chart interaction, loading/error/empty states.
5. Visual regression/manual device verification.

Dependency: Overview may link to modules early, but decision-support summaries consume only stable, freshness-aware outputs. Shared UI/theme changes require smoke testing across all pages.

### Phase 6 — Alerts and automation
1. Freeze stable metric and signal contracts.
2. Define thresholds, timeframes, completed-candle rules, cooldowns and invalidation per signal.
3. Add alert evaluation tests and deduplication.
4. Add Telegram delivery as a separate adapter.
5. Enable BTC-only alerts after dry-run validation.

Dependency: alerts must not be built on unfinished page code or UI state. The old multi-asset alert workflow stays disabled.

## 4. What must ship together vs. independently

**Must be coordinated in one change or ordered prerequisite PRs:**
- Provider schema/adapter changes with corresponding consumer/test updates.
- Metric unit/timeframe semantics with its calculation and tests.
- A secret/configuration gate with the code that reads it.
- Collector output schema with archive reader/merge contract.
- Navigation registration with creation/rename of its target page.
- Shared CSS changes with cross-page smoke testing.

**Should remain independently deployable:**
- Technical, ETF, On-chain, Mining, Macro and Research Notes pages.
- Live ETF API vs. optional private archive history.
- On-chain Active Addresses vs. Mining HashRate.
- Source-health monitoring vs. market-data display.
- Each macro series/provider.
- Telegram delivery vs. signal calculation.

## 5. PR and release discipline

- Keep PRs small and scoped to one module or shared contract.
- Identify prerequisite PR numbers/commits in each PR description.
- Do not merge a consumer before its provider contract and tests are merged.
- Run CI on the exact PR head; after merge, verify main-branch CI.
- For Streamlit, confirm deployed commit and manually smoke-test affected pages, including mobile layout.
- Never claim provider live, secret configured, or deployment verified unless checked.
- Endpoint health is not legal clearance.

## 6. Current known sequence/status

- Core terminal shell and pages: present.
- Technical: Binance Spot + technical calculations present.
- ETF: CryptoETF.today live adapter and optional private archive present; private-use/access gate added in PR #20.
- On-chain: Coin Metrics Community Active Addresses present.
- Mining: Coin Metrics Community HashRate present; difficulty/economics not integrated.
- Source health: automated monitoring and Overview panel present; operational health is not legal approval.
- Mobile UX: shared theme improvements are in PR #21; visual verification pending.
- Macro and Research Notes: pages exist; deeper data/model implementation remains separate.
- Alerts: legacy multi-asset workflow remains disabled; BTC-only rebuild is deferred to Phase 6.

# ETF flow provider contract and Farside handling

## Provider-neutral observation model

The canonical observation is one reporting-date/fund pair:

- `reporting_date`: provider's reporting date, not retrieval date.
- `provider`: source identity (for example `Farside` or `SoSoValue`).
- `fund`: issuer ticker or provider aggregate `Total`.
- `net_flow_usd_m`: signed net flow in USD millions.
- `status`: `reported`, `not_reported`, or `incomplete`.
- `source_retrieved_at`: optional retrieval timestamp.

The provider contract intentionally does not assume that all providers publish the same fields. It normalizes only comparable daily net-flow observations. AUM, cumulative net flow, BTC holdings, traded value, and other metrics remain provider-specific extensions and must not be silently filled from another provider.

## Farside adapter scope

The initial Farside adapter accepts a CSV supplied by an operator. It performs local parsing only and makes no network request. It does not scrape the website, automate a browser, bypass Cloudflare, or schedule collection.

The parser:
- preserves issuer rows and the provider's `Total` row separately;
- stores signed USD-million values using decimal arithmetic;
- treats blank/dash values as `not_reported`, never as zero;
- rejects malformed dates, values, or missing required columns;
- does not calculate a substitute total when the provider's total is absent.

Source: https://farside.co.uk/bitcoin-etf-flow-all-data/

## Rights and activation gate

Farside's public table is visible on the web, but no explicit public licence/API permission has been established for automated extraction, persistent storage, internal dashboard display, or redistribution. Therefore, public visibility is not treated as permission.

Until written permission or clear applicable terms are documented:
- no automated scraping or scheduled fetch;
- no production dashboard display or persistent ingestion;
- no onward sharing or public/commercial use;
- manual operator-provided files may be parsed only when the operator has confirmed they are entitled to use that file for this purpose.

The adapter is an isolated parsing component, not an assertion that Farside data use has been approved.

## Cross-provider comparison rules

1. Align by reporting date and currency/unit before comparing.
2. Keep provider observations separate; never average providers by default.
3. Distinguish `0` (reported zero) from `not_reported` (null) and `incomplete`.
4. Do not compare an incomplete reporting day with a completed day.
5. Preserve provider aggregate totals; do not assume they equal the sum of visible issuer rows where some issuer values are missing.
6. Treat flow as reported ETF net flow, not a tape of actual BTC spot executions. Any USD-to-BTC conversion must be labelled an estimate and disclose its price reference.
7. Provider disagreement is a data-quality flag requiring investigation, not a signal to select whichever value supports a narrative.

## SoSoValue compatibility

SoSoValue remains a separate provider implementation under PR #7 and remains disabled pending written clarification. Both providers can map to the canonical net-flow observation shape, but the SoSoValue-only metrics (cumulative flow, AUM, traded value) are not part of the minimal shared contract. If SoSoValue is not cleared, the Farside provider can be evaluated independently without changing the dashboard's canonical net-flow interface.

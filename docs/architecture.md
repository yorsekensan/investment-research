# Architecture

## Decision

Start with a modular monolith. The product is a personal BTC research platform; microservices and a separate API server would add operational overhead before there is a demonstrated need.

## Logical layers

1. **Presentation** — Streamlit pages. Pages display validated data and research; they do not own provider-specific parsing.
2. **Provider adapters** — one adapter per external source, responsible for transport, authentication, pagination, rate limits, and source metadata.
3. **Validation / canonical contracts** — normalize timestamps, units, symbols, nullability, and provenance. Reject malformed or implausible payloads.
4. **Analytics** — deterministic indicator calculations and metric-specific methodology.
5. **Research** — evidence synthesis, scenario framing, and explicit uncertainty.
6. **Storage** — historical snapshots and metadata, introduced with a tested persistence strategy.

## Data contract requirements

Every observation should retain:
- metric identifier and asset
- observation timestamp (UTC) and retrieval timestamp (UTC)
- value and unit
- provider and source endpoint/series identifier
- frequency and expected publication lag
- quality/status (valid, delayed, stale, missing, revised, rejected)
- methodology/version where derived

Do not silently substitute a proxy for an unavailable metric. Proxies must be explicitly named and separately documented.

## Runtime and persistence

Streamlit is the initial user interface. Local ephemeral disk must not be treated as durable storage on hosted environments. Before scheduled collection is enabled, choose and test a persistence mechanism and retention policy. GitHub Actions schedules are not guaranteed real-time execution.

## Secrets and security

API keys belong in Streamlit secrets or GitHub Actions secrets, never in source control, YAML examples, logs, or screenshots. The application should start in a no-secret mode and clearly show which integrations are disabled.

## Quality gates

A data integration is production-eligible only after:
- schema and timestamp validation
- unit and timezone tests
- rate-limit and retry behaviour
- stale-data handling
- provider attribution and usage-rights review
- documented refresh cadence and known limitations

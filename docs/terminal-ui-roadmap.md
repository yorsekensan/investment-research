# BTC Intelligence Terminal — UI and Runtime Stabilisation Roadmap

## Product acceptance criteria

The application is a read-only Bitcoin research terminal, not a data-entry workspace. User-facing controls are limited to navigation, appearance, chart timeframe/history, refresh, and display filters. No notes, free-form research input, or user-authored persistence.

A release is complete only when:
- Every visible navigation item opens the intended page.
- Every page renders without an uncaught exception on a clean app session.
- Layout remains readable on desktop and mobile widths.
- Each data panel clearly distinguishes observation time, retrieval time, source, freshness, unavailable values, and provider errors.
- No credential, private archive content, or secret is exposed in the public app.
- Automated tests pass and the deployed app is smoke-tested.

## Phase 1 — Immediate UI defect repair

- Correct malformed CSS line breaks in the shared theme stylesheet.
- Verify both Comfort dark and Soft light themes.
- Check sidebar navigation, active-page state, module cards, metric panels, charts, tables, alerts, and mobile spacing.
- Run Python compilation and existing automated tests.

## Phase 2 — Navigation and page integrity

- Audit Overview, Technical, ETF Flows, On-chain, Mining, and Macro & Liquidity.
- Verify every page path in `app.py` exists and each Overview link points to the correct page.
- Remove dead links, duplicated navigation, orphaned pages, and stale page labels.
- Confirm the read-only rule: no text-entry or note-taking workflows.

## Phase 3 — Runtime and data-state reliability

- Exercise each provider's success, empty, stale, timeout, schema-change, and permission-gated states.
- Ensure one provider failure does not crash unrelated modules.
- Make refresh/cache behaviour explicit and predictable.
- Never present stale or synthetic values as live; show unavailable when evidence is insufficient.

## Phase 4 — Terminal visual system

- Establish consistent page headers, section hierarchy, spacing, typography, cards, chart sizing, and status treatments.
- Improve dense information layout without turning pages into raw data dumps.
- Make desktop the primary research layout while preserving responsive mobile reading.
- Keep controls minimal and visually distinct from data output.

## Phase 5 — Quality gates and release

- Add or strengthen tests for navigation targets, theme CSS, provider-state rendering, and page imports.
- Run all CI checks on the pull request.
- Review the diff and deploy through Streamlit Community Cloud.
- Smoke-test every page and both themes on the deployed app before declaring completion.

## Known limitations

Automated source and CI checks cannot fully prove the deployed browser layout. Final visual acceptance requires a live browser smoke test. Public app visibility must not be used to expose private archives or secrets; data-use gates remain in force.

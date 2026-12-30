# BTC Intelligence Terminal — visual system

## Design direction

The interface uses an institutional research-terminal direction without copying Bloomberg's product identity or dense legacy layout. The visual language is a modern dark research desk: graphite/navy surfaces, restrained amber emphasis, cyan information accents, compact typography and clear module hierarchy.

## Principles

- Evidence and data quality take visual priority over decoration.
- No fabricated price, performance, regime, score or freshness indicator.
- Module status labels describe implementation state, not market conditions.
- The shared theme is applied centrally from `app.py` so every page uses the same visual foundation.
- Existing page logic and data calculations remain unchanged in this visual milestone.
- Responsive spacing is retained for narrow screens; the Streamlit sidebar remains the primary navigation.

## Palette

| Token | Value | Purpose |
|---|---|---|
| Background | `#0B1018` | Main canvas |
| Panel | `#111A27` | Cards and controls |
| Secondary panel | `#152132` | Elevated surfaces |
| Border | `#26364A` | Separation |
| Text | `#E7EDF5` | Primary text |
| Muted | `#8FA1B7` | Secondary text |
| Amber | `#E6AD55` | Brand / emphasis |
| Cyan | `#62C4D7` | Information accent |
| Green | `#62C99A` | Positive implementation status only |

## Future UI iterations

1. Add a compact global data-freshness strip only after each provider exposes reliable timestamps and status.
2. Add a market snapshot header only when the underlying price and derived metrics pass source and validation checks.
3. Standardize Plotly chart backgrounds, grids, typography and hover metadata across analytical pages.
4. Add mobile-specific navigation refinements after reviewing the deployed app on actual devices.

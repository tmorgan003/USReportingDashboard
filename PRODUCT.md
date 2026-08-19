# US Reporting Dashboard

A local Streamlit prototype turning public datasets from data.gov, the US Census Bureau, and
the US Treasury into business-style KPI dashboards. 25 reports grouped into 7 categories
(Population & Society, Economy & Housing, Environment, Transportation, Public Safety, Federal
Finance, Just for Fun) behind one categorized navigation shell. Operate-mode surface: analysts
scanning KPIs, trends, and comparisons across many report types, not a marketing page.

## Brand color palette (confirmed)

Five-color palette, confirmed by the user:

| Role slot | Hex | Swatch |
|---|---|---|
| 1 | `#f1ecce` | pale cream |
| 2 | `#439775` | teal green |
| 3 | `#086788` | deep teal blue |
| 4 | `#da4167` | pink-red |
| 5 | `#694d75` | purple |

This is the confirmed brand commitment for this project — use these hues (not the dataviz
reference palette in `common.py`) for any product-identity color work, e.g. category
wayfinding in navigation. `common.py`'s existing `CATEGORICAL`/`BLUE`/`MUTED` constants remain
in place for chart data-visualization encoding specifically (validated for CVD-safety and
chart-surface contrast) — the two palettes serve different jobs and are not meant to merge.

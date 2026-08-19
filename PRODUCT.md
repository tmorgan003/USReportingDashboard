# US Reporting Dashboard

A local Streamlit prototype turning public datasets into business-style KPI dashboards. 40
reports grouped into 10 categories (Population & Society, Economy & Housing, Environment,
Transportation, Public Safety, Federal Finance, Just for Fun, International Development, Global
Health, Labor & Prices) behind one categorized navigation shell, plus a Settings page for
refreshing report data. Operate-mode surface: analysts scanning KPIs, trends, and comparisons
across many report types, not a marketing page.

## Brand color palette (confirmed)

Five-color palette, confirmed by the user:

| Role slot | Hex | Swatch |
|---|---|---|
| 1 | `#f1ecce` | pale cream |
| 2 | `#439775` | teal green |
| 3 | `#086788` | deep teal blue |
| 4 | `#da4167` | pink-red |
| 5 | `#694d75` | purple |

This is the confirmed brand commitment for this project, use these hues (not the dataviz
reference palette in `common.py`) for any product-identity color work, e.g. category
wayfinding in navigation. `common.py`'s existing `CATEGORICAL`/`BLUE`/`MUTED` constants remain
in place for chart data-visualization encoding specifically (validated for CVD-safety and
chart-surface contrast); the two palettes serve different jobs and are not meant to merge. With
10 categories sharing a 5-color palette, most colors are reused across two categories, matching
the pattern already set by Economy & Housing / Federal Finance and Transportation / Just for Fun.

## Data refresh (Settings page)

Each report's data can be re-fetched from its source API via the Settings page, backed by the
source registry in `data_sources.py`. Census Bureau refreshes need a `CENSUS_API_KEY`
environment variable; Baby Names can't be refreshed automatically at all (SSA blocks scripted
downloads) and is marked "Manual only". See `README.md`'s "Refreshing data" section for details.

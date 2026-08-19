# US Reporting Dashboard

A local Streamlit prototype turning public datasets into business-style KPI dashboards, the
kind of view an analyst would use to brief stakeholders on where the numbers stand and how
they're trending. 40 reports grouped into 10 categories, sharing one navigation shell.

## Reports

| Category | Reports (alphabetical) |
|---|---|
| Population & Society | Baby Names, County Population, Disability, Education, Foreign-Born Population, Health Insurance, Household Size, Median Age, Population, Veterans |
| Economy & Housing | Home Values, Homeownership, Household Income, Poverty, Rent, Unemployment |
| Environment | Air Quality |
| Transportation | Commute Time, Electric Vehicles, Public Transit |
| Public Safety | Chicago Crime, LA Crime, NYC Collisions |
| Federal Finance | Treasury Debt |
| Just for Fun | Powerball |
| International Development | CO2 Emissions, GDP per Capita, Life Expectancy, Primary Enrollment, World Population |
| Global Health | Maternal Mortality, Measles Vaccine Coverage, NCD Mortality Risk, Physicians Density, TB Treatment Coverage |
| Labor & Prices | CPI by Category, Earnings by Sector, Employment by Sector, Productivity by Sector, Unemployment by Group |

See `SOURCES.md` for exact source URLs, retrieval dates, and the filtering and cleaning applied
to each of the 40 datasets. Most Census reports are ACS 1-Year Estimates by state and year (some
are subject-table percentages, e.g. Unemployment, Disability, Public Transit; a few are derived
ratios, e.g. Poverty Rate, Homeownership Rate, Foreign-Born Rate). The rest come from data.gov
publishers (EPA, WA State, NY Lottery, SSA, LA/NYC/Chicago open-data portals), the US Treasury
Fiscal Data API, World Bank Open Data, the WHO Global Health Observatory, and the US Bureau of
Labor Statistics.

The 17 Census reports need a free Census API key to *re-fetch* their data (see "Census API key"
below); the app itself ships with the CSVs already fetched, so running it needs no key. The
other 23 reports need nothing at all, ever (BLS accepts an optional key for a higher rate limit).

Every report has the same shape: a KPI row (with a year-over-year delta), a trend chart, a
top-N category breakdown chart with an "Other" bucket, a side-by-side comparison view, a
sortable detail table, auto-generated plain-language insights, and sidebar filters (year range
plus category multi-select) that everything above updates against live.

## Install & run

```bash
pip install -r requirements.txt
streamlit run Home.py
```

On Windows, once dependencies are installed, `start_app.bat` starts the app and opens it in
your browser after a short delay, just double-click it.

Then open the URL Streamlit prints (usually http://localhost:8501). `Home.py` sets up
Streamlit's native categorized navigation (`st.navigation` with section groups, sorted
alphabetically within each section) and dispatches to the report pages, no custom router code.

## Refreshing data

The Settings page (in the sidebar, above the category sections) can re-fetch any report's data
straight from its source API. It's backed by `data_sources.py`, a registry of every report's
fetch function grouped by publisher, so you can refresh one report, one whole source, or
everything. Refreshing a report overwrites its CSV in `data/` and clears the app's cache so
every open report picks up the new data.

Two sources need setup before their refresh buttons work:

- **US Census Bureau** (17 reports) needs a `CENSUS_API_KEY` environment variable (see below).
  Without it, the Settings page shows a warning and disables that source's refresh buttons.
- **Baby Names** can't be refreshed automatically at all. SSA's site blocks scripted downloads
  of `names.zip` (its WAF rejects non-browser requests), so that one is "Manual only" in
  Settings: download it yourself via a browser and replace `data/baby_names.csv`.

FRED and Google BigQuery Public Datasets and Kaggle Datasets aren't wired up, they need
credentials (a FRED API key, Google Cloud credentials, and a Kaggle account token respectively)
that this project doesn't currently have on file.

## Census API key

The 17 Census reports read from pre-fetched CSVs already checked into `data/`, so **the app
itself needs no key to run**. A key is only needed if you want to re-fetch or extend that data
yourself, either from Settings or by hand:

1. Sign up for free at https://api.census.gov/data/key_signup.html and confirm via email
   (activation can take a few minutes after confirming).
2. Set it as the `CENSUS_API_KEY` environment variable so `data_sources.py` can find it, or
   pass it as `&key=YOUR_KEY` on requests to `api.census.gov` by hand, e.g.:
   `https://api.census.gov/data/2023/acs/acs1?get=NAME,B01003_001E&for=state:*&key=YOUR_KEY`

## Project structure

```
reporting-dashboard/
  Home.py                    # entry point: st.navigation with category sections, then pg.run()
  common.py                  # shared chart/KPI/style helpers, incl. the site header
  data_sources.py            # registry of every report's fetch function, used by Settings
  .streamlit/config.toml     # dark theme (colors only)
  pages/
    0_Overview.py             # Home page content
    1-25_*.py                 # the original 25 reports (data.gov, Census, Treasury)
    26-40_*.py                # World Bank, WHO, and BLS reports added later
    41_Settings.py            # refresh reports from Settings
  data/                       # CSVs, see SOURCES.md for what's in each
  SOURCES.md                  # exact source URLs, retrieval dates, filtering notes, per report
  requirements.txt
  README.md
  screenshot.png
```

Filenames keep their original numeric order (the order each report was added), but the sidebar
nav in `Home.py` groups and alphabetizes them by category, file order and nav order are
intentionally independent.

Each report page is self-contained (`load_data`, `filter_data`, then KPIs/charts/insights);
`common.py` holds only what's genuinely shared, chart builders, KPI math, the palette, and the
site header, so no page repeats `st.set_page_config` or theming boilerplate.

## Data quality notes

Each report's page in `SOURCES.md` has the specifics; the short version:

- **Air Quality** - no missing values; one non-state category (`Country Of Mexico`, a border
  monitor) dropped.
- **Electric Vehicles** - trimmed from a 44 MB, 16-column raw export to the 6 columns used;
  68 rows with a missing county or model year dropped.
- **Powerball** - 210 early rows dropped (no Power Play multiplier existed yet).
- **Baby Names** - `ssa.gov` blocks scripted downloads (WAF 403 regardless of headers); pulled
  via a real browser session instead. No missing values.
- **LA Crime, NYC Collisions, Chicago Crime** - all three pulled pre-aggregated via a SoQL
  query against the Socrata API rather than raw incident-level dumps (LA's alone would have
  been ~950k rows), so each ships as a small, clean summary table with no nulls.
- **All 17 Census reports** - Census stopped allowing keyless API requests; all needed a free
  API key (see above). No missing values in any of them. Household Income, Home Values,
  Poverty, Unemployment, Education, Health Insurance, Rent, Homeownership, Disability,
  Veterans, Foreign-Born Population, Commute Time, and Public Transit are all medians or
  rates/percentages, so each report's headline KPI averages across states rather than summing
  (summing a median or a percent across states isn't a real number).
- **County Population** - uses ACS 5-Year (not 1-Year) estimates so every county is covered,
  not just the ~65,000-population-plus ones. County names repeat across states, so the report
  combines `County, State` into one label for charts and filters.
- **Veterans** - the Census subject table has separate "count" and "percent" columns under
  similar-looking variable IDs (`S2101_C03` is a raw count, `S2101_C04` is the percent); the
  wrong one was caught by checking Alaska's value against its known highest-in-the-nation
  veteran share before fetching all years.
- **Treasury Debt** - the only pre-existing report where summing across categories is
  meaningful (the two debt categories add up to actual total public debt), so unlike the
  Census rate/median reports, its headline KPI is a real sum (the latest year's total), not an
  average.
- **World Bank, WHO GHO, BLS (15 reports)** - all use a fixed list of 49 major countries (for
  World Bank and WHO) so charts stay readable instead of listing all ~200 countries and
  territories the raw APIs return. BLS reports use a curated set of 5 to 7 well-known series
  IDs per report (unemployment by demographic group, CPI by spending category, employment and
  earnings by industry sector, and productivity by sector) rather than the full catalog, since
  BLS's keyless API is capped at 25 series and 10 years of history per request.

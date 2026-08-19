# US Reporting Dashboard

A local Streamlit prototype turning public datasets from data.gov, the US Census Bureau, and
the US Treasury into business-style KPI dashboards — the kind of view an analyst would use to
brief stakeholders on where the numbers stand and how they're trending. Twenty-five reports,
grouped into seven categories, sharing one navigation shell.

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

See `SOURCES.md` for exact source URLs, retrieval dates, and the filtering/cleaning applied to
each of the 25 datasets — most are Census ACS 1-Year Estimates by state and year (some are
subject-table percentages, e.g. Unemployment, Disability, Public Transit; a few are derived
ratios, e.g. Poverty Rate, Homeownership Rate, Foreign-Born Rate). The rest: Air Quality (EPA),
Electric Vehicles (WA State), Powerball (NY Lottery), Baby Names (SSA), LA/NYC/Chicago crime
and collision data (city open-data portals), County Population (Census, 5-Year estimates via
the geography API), and Treasury Debt (US Treasury Fiscal Data API).

The sixteen Census reports need a free Census API key to *re-fetch* their data (see "Census API
key" below) — the app itself ships with the CSVs already fetched, so running it needs no key.
The other nine reports need nothing at all, ever.

Every report has the same shape: a KPI row (with a year-over-year delta), a trend chart, a
top-N category breakdown chart with an "Other" bucket, a side-by-side comparison view, a
sortable detail table, auto-generated plain-language insights, and sidebar filters (year range
+ category multi-select) that everything above updates against live.

## Install & run

```bash
pip install -r requirements.txt
streamlit run Home.py
```

On Windows, once dependencies are installed, `start_app.bat` starts the app and opens it in
your browser after a short delay — just double-click it.

Then open the URL Streamlit prints (usually http://localhost:8501). `Home.py` sets up
Streamlit's native categorized navigation (`st.navigation` with section groups, sorted
alphabetically within each section) and dispatches to the report pages — no custom router
code.

## Census API key

The sixteen Census reports read from pre-fetched CSVs already checked into `data/`, so **the
app itself needs no key to run**. A key is only needed if you want to re-fetch or extend that
data yourself:

1. Sign up for free at https://api.census.gov/data/key_signup.html and confirm via email
   (activation can take a few minutes after confirming).
2. Pass it as `&key=YOUR_KEY` on requests to `api.census.gov`, e.g.:
   `https://api.census.gov/data/2023/acs/acs1?get=NAME,B01003_001E&for=state:*&key=YOUR_KEY`

## Project structure

```
reporting-dashboard/
  Home.py                    # entry point: st.navigation with category sections, then pg.run()
  common.py                  # shared chart/KPI/style helpers, incl. the site header
  .streamlit/config.toml     # dark theme (colors only)
  pages/
    0_Overview.py              # Home page content (dispatched via st.navigation, not auto-discovered)
    1_Air_Quality.py            9_Poverty.py                18_Foreign_Born.py
    2_Electric_Vehicles.py     10_Unemployment.py            19_Rent.py
    3_Powerball.py             11_Home_Values.py              20_Homeownership.py
    4_Baby_Names.py            12_Education.py                21_Commute_Time.py
    5_Crime.py                 13_Health_Insurance.py         22_Public_Transit.py
    6_Population.py            14_Household_Size.py           23_NYC_Collisions.py
    7_Household_Income.py      15_Median_Age.py                24_Chicago_Crime.py
    8_County_Population.py     16_Disability.py                25_Treasury_Debt.py
                                17_Veterans.py
  data/                       # 35 CSVs — see SOURCES.md for what's in each
  SOURCES.md                 # exact source URLs, retrieval dates, filtering notes — per report
  requirements.txt
  README.md
  screenshot.png
```

Filenames keep their original numeric order (the order each report was added), but the sidebar
nav in `Home.py` groups and alphabetizes them by category — file order and nav order are
intentionally independent.

Each report page is self-contained (`load_data`, `filter_data`, then KPIs/charts/insights);
`common.py` holds only what's genuinely shared — chart builders, KPI math, the palette, and the
site header — so no page repeats `st.set_page_config` / theming boilerplate.

## Data quality notes

Each report's page in `SOURCES.md` has the specifics; the short version:

- **Air Quality** — no missing values; one non-state category (`Country Of Mexico`, a border
  monitor) dropped.
- **Electric Vehicles** — trimmed from a 44 MB / 16-column raw export to the 6 columns used;
  68 rows with a missing county or model year dropped.
- **Powerball** — 210 early rows dropped (no Power Play multiplier existed yet).
- **Baby Names** — `ssa.gov` blocks scripted downloads (WAF 403 regardless of headers); pulled
  via a real browser session instead. No missing values.
- **LA Crime / NYC Collisions / Chicago Crime** — all three pulled pre-aggregated via a SoQL
  query against the Socrata API rather than raw incident-level dumps (LA's alone would have
  been ~950k rows), so each ships as a small, clean summary table with no nulls.
- **All 16 Census reports** — Census stopped allowing keyless API requests; all needed a free
  API key (see above). No missing values in any of them. Household Income, Home Values,
  Poverty, Unemployment, Education, Health Insurance, Rent, Homeownership, Disability,
  Veterans, Foreign-Born Population, Commute Time, and Public Transit are all medians or
  rates/percentages, so each report's headline KPI averages across states rather than summing
  (summing a median or a percent across states isn't a real number).
- **County Population** — uses ACS 5-Year (not 1-Year) estimates so every county is covered,
  not just the ~65,000-population-plus ones. County names repeat across states, so the report
  combines `County, State` into one label for charts and filters.
- **Veterans** — the Census subject table has separate "count" and "percent" columns under
  similar-looking variable IDs (`S2101_C03` is a raw count, `S2101_C04` is the percent); the
  wrong one was caught by checking Alaska's value against its known highest-in-the-nation
  veteran share before fetching all years.
- **Treasury Debt** — the only report where summing across categories is meaningful (the two
  debt categories add up to actual total public debt), so unlike the Census rate/median
  reports, its headline KPI is a real sum (the latest year's total), not an average.

# Data Sources

Twenty-five reports, twenty-five datasets, from three kinds of source: eight pulled from
data.gov or a data.gov-cataloged agency/state portal, sixteen pulled directly from the US
Census Bureau's own data API, and one pulled from the US Treasury's Fiscal Data API. Only the
sixteen Census reports need a free Census API key (instant signup, confirm-by-email, no
approval wait) — everything else needs no signup or key at all.

---

## 1. Air Quality

**Dataset:** EPA Air Quality System (AQS) — Annual AQI by County
**Publisher:** US Environmental Protection Agency (cataloged on data.gov, environment domain)
**Landing page:** https://www.epa.gov/outdoor-air-quality-data/download-daily-data
**Direct download pattern:** `https://aqs.epa.gov/aqsweb/airdata/annual_aqi_by_county_<YEAR>.zip`
**Retrieved:** 2026-08-18

## Files

Downloaded one zip per year for 2015–2024 (10 files), unzipped to:

- `data/annual_aqi_by_county_2015.csv` ... `data/annual_aqi_by_county_2024.csv` (raw, as downloaded)
- `data/air_quality_by_county.csv` — the 10 years concatenated into one file, used by the app (10,150 rows, 0.67 MB)

No API key or signup required — these are static, publicly downloadable CSVs (zipped).

## Filtering / cleaning applied

- Concatenated 2015–2024 into a single file (no row-level filtering; the source files are already county/year summaries, well under the 50MB limit).
- The app (`app.py`) drops one row group at load time: 16 rows for `Country Of Mexico` (a single US-side border air monitor attributed to Mexico in the source data), since it isn't a US state and doesn't fit the "by state" categorical dimension.
- No missing values were present in the source columns used (`State`, `County`, `Year`, AQI day-count columns).
- The app derives one column not in the source: `Unhealthy Air Days` = sum of `Unhealthy for Sensitive Groups Days` + `Unhealthy Days` + `Very Unhealthy Days` + `Hazardous Days`, used as the main headline measure.

## Columns (source)

`State, County, Year, Days with AQI, Good Days, Moderate Days, Unhealthy for Sensitive Groups Days, Unhealthy Days, Very Unhealthy Days, Hazardous Days, Max AQI, 90th Percentile AQI, Median AQI, Days CO, Days NO2, Days Ozone, Days PM2.5, Days PM10`

---

## 2. Electric Vehicles

**Dataset:** Electric Vehicle Population Data
**Publisher:** Washington State Department of Licensing (data.wa.gov, cataloged on data.gov — #5 by popularity)
**Catalog page:** https://catalog.data.gov/dataset/electric-vehicle-population-data
**Direct download:** `https://data.wa.gov/api/views/f6w7-q2d2/rows.csv?accessType=DOWNLOAD`
**Retrieved:** 2026-08-18

**File:** `data/ev_population.csv` (182,978 rows, 11.1 MB)

No API key required — this is Socrata's public CSV export endpoint.

**Filtering applied:** the raw export is 183,046 rows × 16 columns (44 MB). Trimmed to the 6
columns the report uses (`County, State, Model Year, Make, Electric Vehicle Type, Electric
Range`) and kept only `State == 'WA'` rows (a handful are out-of-state registrations). No
missing values in the columns used after dropping rows with a null `County` or `Model Year`
(68 rows).

---

## 3. Powerball

**Dataset:** Lottery Powerball Winning Numbers: Beginning 2010
**Publisher:** New York State Gaming Commission (data.ny.gov, cataloged on data.gov — #8 by popularity)
**Catalog page:** https://catalog.data.gov/dataset/lottery-powerball-winning-numbers-beginning-2010
**Direct download:** `https://data.ny.gov/api/views/d6yy-54nr/rows.csv?accessType=DOWNLOAD`
**Retrieved:** 2026-08-18

**File:** `data/powerball.csv` (1,981 rows, 64 KB)

No API key required.

**Filtering applied:** dropped 210 rows with a missing `Multiplier` (the Power Play multiplier
didn't exist for the earliest draws in the file). The report derives `Powerball Number` by
splitting the `Winning Numbers` string and taking the last value (the red ball).

---

## 4. Baby Names

**Dataset:** Baby Names from Social Security Card Applications - National Data
**Publisher:** Social Security Administration (cataloged on data.gov — #10 by popularity)
**Catalog page:** https://catalog.data.gov/dataset/baby-names-from-social-security-card-applications-national-data
**Direct download:** `https://www.ssa.gov/oact/babynames/names.zip`
**Retrieved:** 2026-08-18

**File:** `data/baby_names.csv` (2,181,032 rows, 39 MB) — the 146 yearly `yobYYYY.txt` files
(1880–2025) from the zip, concatenated with a `Year` column added. Columns: `Name, Sex, Count, Year`.

No API key required, but note: `ssa.gov` blocks the request when it doesn't come from a real
browser session (curl gets a 403 from their WAF regardless of User-Agent). Retrieved via an
actual browser instead of a scripted request; the raw zip wasn't kept in this repo since the
derived CSV is complete and reproducible from it.

**Filtering applied:** none beyond dropping any row with a missing `Name`, `Year`, or `Count`
(there were none — SSA's own files already exclude names given to fewer than 5 babies in a
year for privacy). Both sexes are kept as separate rows; the report's charts group by `Name`
and sum across sex.

---

## 5. LA Crime

**Dataset:** Crime Data from 2020 to Present
**Publisher:** Los Angeles Police Department (data.lacity.org, cataloged on data.gov — crime domain)
**Catalog page:** https://catalog.data.gov/dataset/crime-data-from-2020-to-present
**Resource:** Socrata dataset `2nrs-mtv8`
**Retrieved:** 2026-08-18

**File:** `data/la_crime.csv` (9,750 rows, 452 KB) — pre-aggregated server-side via a SoQL
query against the Socrata API, rather than downloading the ~950k-row raw incident file:

```
https://data.lacity.org/resource/2nrs-mtv8.csv
  ?$select=area_name,date_extract_y(date_occ) as year,crm_cd_desc as crime_type,count(*) as incidents
  &$group=area_name,year,crm_cd_desc
```

Columns: `Area, Year, Crime Type, Incidents` (incident counts by LAPD area, year, and crime
type, 2020–2024). No API key required — the Socrata SODA API allows this without an app
token at this query volume.

**Filtering applied:** none needed; the aggregation query returns a clean, complete table
(no nulls in any column).

---

## 6. Population

**Dataset:** American Community Survey (ACS) 1-Year Estimates — Total Population (`B01003_001E`)
**Publisher:** US Census Bureau
**API docs:** https://www.census.gov/data/developers/data-sets.html
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1?get=NAME,B01003_001E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_population.csv` (676 rows, 17 KB) — one API call per year, 2010–2023
(13 years; ACS didn't run a 1-year survey in 2020 because of the pandemic), concatenated
with a `Year` column. Columns: `State, Year, Population`.

**API key required** — the Census API stopped allowing keyless requests; a free key from
https://api.census.gov/data/key_signup.html (instant issue after you click the confirmation
email, no approval wait) is passed as `&key=...` on each request. The key is only used at
fetch time — it's not embedded in the app, since the app reads the pre-fetched CSV.

**Filtering applied:** none; no missing values in the columns used. ACS 1-year estimates only
cover geographies with population ≥ 65,000, so a few small states/territories may be thin in
some years — not an issue at the state level.

---

## 7. Household Income

**Dataset:** American Community Survey (ACS) 1-Year Estimates — Median Household Income (`B19013_001E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1?get=NAME,B19013_001E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_income.csv` (676 rows, 16 KB) — same year range and method as Population.
Columns: `State, Year, Median Household Income`.

**Filtering applied:** none; no missing values. Note: this is a median, so summing it across
states (as the shared chart helpers do for the trend/breakdown charts) doesn't produce a
real national figure — the report's headline KPI uses the average across states instead,
computed directly on the page rather than through the shared sum-based KPI helper.

---

## 8. County Population

**Dataset:** American Community Survey (ACS) 5-Year Estimates — Total Population (`B01003_001E`), county geography
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs5?get=NAME,B01003_001E&for=county:*`
**Retrieved:** 2026-08-18

**File:** `data/census_county_population.csv` (19,326 rows, 0.74 MB) — one API call per year,
2018–2023 (6 years), using the geography API's `for=county:*` parameter to pull all ~3,200
US counties in a single request per year. Columns: `County, State, Year, Population`.

Uses the **5-year** ACS estimates rather than 1-year, since 1-year estimates only publish for
geographies above 65,000 people — that would drop most rural counties. 5-year estimates cover
every county.

**Filtering applied:** none; no missing values. County names repeat across states (e.g. many
states have a "Washington County"), so the report combines `County` and `State` into one
category label (`Autauga County, Alabama`) for charts and filters.

---

## 9. Poverty

**Dataset:** American Community Survey (ACS) 1-Year Estimates — Poverty Status (`B17001_001E`, `B17001_002E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1?get=NAME,B17001_001E,B17001_002E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_poverty.csv` (416 rows, 12 KB) — one API call per year, 2015–2023
(8 years; ACS didn't run a 1-year survey in 2020). Poverty rate is derived on fetch as
`B17001_002E / B17001_001E * 100`. Columns: `State, Year, Poverty Rate`.

**Filtering applied:** none; no missing values.

---

## 10. Unemployment

**Dataset:** American Community Survey (ACS) 1-Year Estimates, Subject Table — Employment Status (`S2301_C04_001E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1/subject?get=NAME,S2301_C04_001E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_unemployment.csv` (416 rows, 10 KB) — same year range and method as
Poverty, from the `/acs/acs1/subject` endpoint (subject tables, `S`-prefixed, live under a
different path than detailed `B`-prefixed tables). Columns: `State, Year, Unemployment Rate`.

**Filtering applied:** none; no missing values.

---

## 11. Home Values

**Dataset:** American Community Survey (ACS) 1-Year Estimates — Median Value of Owner-Occupied Housing Units (`B25077_001E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1?get=NAME,B25077_001E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_home_value.csv` (416 rows, 11 KB). Columns: `State, Year, Median Home Value`.

**Filtering applied:** none; no missing values. Like Household Income, this is a median, so
the report's headline KPI averages across states rather than summing.

---

## 12. Education

**Dataset:** American Community Survey (ACS) 1-Year Estimates, Subject Table — Educational Attainment (`S1501_C02_015E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1/subject?get=NAME,S1501_C02_015E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_education.csv` (416 rows, 11 KB) — percent of adults 25+ with a
bachelor's degree or higher. Columns: `State, Year, Bachelors Degree Or Higher`.

**Filtering applied:** none; no missing values.

---

## 13. Health Insurance

**Dataset:** American Community Survey (ACS) 1-Year Estimates, Subject Table — Health Insurance Coverage (`S2701_C05_001E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1/subject?get=NAME,S2701_C05_001E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_uninsured.csv` (416 rows, 10 KB) — percent of the population without
health insurance. Columns: `State, Year, Uninsured Rate`.

**Filtering applied:** none; no missing values.

---

## 14. Household Size

**Dataset:** American Community Survey (ACS) 1-Year Estimates — Average Household Size (`B25010_001E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1?get=NAME,B25010_001E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_household_size.csv` (416 rows, 10 KB). Columns: `State, Year, Avg Household Size`.

**Filtering applied:** none; no missing values.

---

## 15. Median Age

**Dataset:** American Community Survey (ACS) 1-Year Estimates — Median Age (`B01002_001E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1?get=NAME,B01002_001E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_median_age.csv` (416 rows, 10 KB). Columns: `State, Year, Median Age`.

**Filtering applied:** none; no missing values.

---

## 16. Disability

**Dataset:** American Community Survey (ACS) 1-Year Estimates, Subject Table — Disability Status (`S1810_C03_001E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1/subject?get=NAME,S1810_C03_001E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_disability.csv` (416 rows, 10 KB) — percent of the civilian
noninstitutionalized population with a disability. Columns: `State, Year, Disability Rate`.

**Filtering applied:** none; no missing values.

---

## 17. Veterans

**Dataset:** American Community Survey (ACS) 1-Year Estimates, Subject Table — Veteran Status (`S2101_C04_001E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1/subject?get=NAME,S2101_C04_001E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_veterans.csv` (416 rows, 10 KB) — veteran share of the civilian
population 18+. Columns: `State, Year, Veteran Rate`. Note: `S2101_C03_001E` is a raw veteran
*count*, not a percent — the percent column is `C04`, confirmed against Alaska's known
above-average veteran share (10.1%, the highest of any state) before fetching all years.

**Filtering applied:** none; no missing values.

---

## 18. Foreign-Born Population

**Dataset:** American Community Survey (ACS) 1-Year Estimates — Nativity (`B05002_001E`, `B05002_013E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1?get=NAME,B05002_001E,B05002_013E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_foreign_born.csv` (416 rows, 10 KB) — foreign-born rate derived as
`B05002_013E / B05002_001E * 100`. Columns: `State, Year, Foreign-Born Rate`.

**Filtering applied:** none; no missing values.

---

## 19. Rent

**Dataset:** American Community Survey (ACS) 1-Year Estimates — Median Gross Rent (`B25064_001E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1?get=NAME,B25064_001E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_rent.csv` (416 rows, 11 KB). Columns: `State, Year, Median Gross Rent`.

**Filtering applied:** none; no missing values. A median, so the headline KPI averages across
states rather than summing.

---

## 20. Homeownership

**Dataset:** American Community Survey (ACS) 1-Year Estimates — Tenure (`B25003_001E`, `B25003_002E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1?get=NAME,B25003_001E,B25003_002E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_homeownership.csv` (416 rows, 11 KB) — homeownership rate derived as
`B25003_002E / B25003_001E * 100` (owner-occupied / total occupied units). Columns:
`State, Year, Homeownership Rate`.

**Filtering applied:** none; no missing values.

---

## 21. Commute Time

**Dataset:** American Community Survey (ACS) 1-Year Estimates, Subject Table — Commuting Characteristics (`S0801_C01_046E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1/subject?get=NAME,S0801_C01_046E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_commute_time.csv` (416 rows, 10 KB) — mean travel time to work, in
minutes. Columns: `State, Year, Mean Commute Time`.

**Filtering applied:** none; no missing values.

---

## 22. Public Transit

**Dataset:** American Community Survey (ACS) 1-Year Estimates, Subject Table — Commuting Characteristics (`S0801_C01_009E`)
**Publisher:** US Census Bureau
**Endpoint:** `https://api.census.gov/data/<year>/acs/acs1/subject?get=NAME,S0801_C01_009E&for=state:*`
**Retrieved:** 2026-08-18

**File:** `data/census_public_transit.csv` (416 rows, 10 KB) — share of commuters using public
transportation. Columns: `State, Year, Public Transit Rate`.

**Filtering applied:** none; no missing values.

---

## 23. NYC Collisions

**Dataset:** Motor Vehicle Collisions - Crashes
**Publisher:** NYPD, via data.cityofnewyork.us (Socrata, cataloged on data.gov)
**Resource:** Socrata dataset `h9gi-nx95`
**Retrieved:** 2026-08-18

**File:** `data/nyc_collisions.csv` (75 rows, ~2 KB) — pre-aggregated server-side via a SoQL
query by borough and year, 2012-present:

```
https://data.cityofnewyork.us/resource/h9gi-nx95.csv
  ?$select=borough,date_extract_y(crash_date) as year,count(*) as crashes,sum(number_of_persons_injured) as injuries
  &$where=borough IS NOT NULL
  &$group=borough,year
```

Columns: `Borough, Year, Crashes, Injuries`. No API key required.

**Filtering applied:** excluded rows with a null borough (~690k of the underlying ~2.1M raw
rows have no borough recorded) via the `$where` clause in the query itself.

---

## 24. Chicago Crime

**Dataset:** Crimes - 2001 to Present
**Publisher:** Chicago Police Department, via data.cityofchicago.org (Socrata, cataloged on data.gov)
**Resource:** Socrata dataset `ijzp-q8t2`
**Retrieved:** 2026-08-18

**File:** `data/chicago_crime.csv` (800 rows, ~30 KB) — pre-aggregated server-side via a SoQL
query by crime type and year, 2001-present:

```
https://data.cityofchicago.org/resource/ijzp-q8t2.csv
  ?$select=primary_type as crime_type,year,count(*) as incidents
  &$group=primary_type,year
```

Columns: `Crime Type, Year, Incidents`. No API key required.

**Filtering applied:** none needed; the aggregation query returns a clean, complete table.

---

## 25. Treasury Debt

**Dataset:** Debt to the Penny
**Publisher:** US Department of the Treasury, Bureau of the Fiscal Service
**API docs:** https://fiscaldata.treasury.gov/datasets/debt-to-the-penny/debt-to-the-penny
**Endpoint:** `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_to_penny`
**Retrieved:** 2026-08-18

**File:** `data/treasury_debt.csv` (32 rows, ~1 KB) — filtered to December records from
2010–2025 via the API's own `filter` parameter, then reduced to one year-end snapshot per year
(the latest December record) and reshaped into two rows per year — `Debt Held by the Public`
and `Intragovernmental Holdings` — matching the shape every other report uses (one row per
category per year). No API key required; this is a fully public Treasury API.

**Filtering applied:** as above. Unlike the rate/median-based Census reports, this measure
*is* summable — the two categories add up to the actual total public debt outstanding — so
the report's headline KPI uses the latest year's total rather than an average.

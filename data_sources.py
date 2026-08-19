"""Registry of every report's data source and a function to re-fetch it, used by the Settings page.

Each entry reproduces the exact fetch documented in SOURCES.md for that report. Grouped by
publisher so the Settings page can refresh one report, one whole source, or everything.
"""
import io
import os
import zipfile

import pandas as pd
import requests

DATA_DIR = "data"
TIMEOUT = 60

WB_COUNTRIES = ["USA", "CHN", "IND", "JPN", "DEU", "GBR", "FRA", "ITA", "BRA", "CAN", "RUS", "KOR",
                "AUS", "ESP", "MEX", "IDN", "NLD", "SAU", "TUR", "CHE", "POL", "ARG", "SWE", "BEL",
                "THA", "IRN", "AUT", "NOR", "ARE", "NGA", "EGY", "ZAF", "PHL", "PAK", "BGD", "VNM",
                "ISR", "IRL", "SGP", "MYS", "COL", "CHL", "KEN", "ETH", "GRC", "PRT", "NZL", "DNK", "FIN"]


def _save(df: pd.DataFrame, out_file: str) -> int:
    df.to_csv(f"{DATA_DIR}/{out_file}", index=False)
    return len(df)


def _require_key(env_var: str, source: str) -> str:
    key = os.environ.get(env_var)
    if not key:
        raise RuntimeError(f"Set the {env_var} environment variable to refresh {source} reports.")
    return key


# ---------------------------------------------------------------------------
# Census Bureau (17 reports, all via the ACS API, needs CENSUS_API_KEY)
# ---------------------------------------------------------------------------

def fetch_census_state(codes: list[str], derive, out_col: str, out_file: str, years: list[int], subject: bool = False) -> int:
    key = _require_key("CENSUS_API_KEY", "Census Bureau")
    base = "acs1/subject" if subject else "acs1"
    rows = []
    for year in years:
        r = requests.get(f"https://api.census.gov/data/{year}/acs/{base}",
                          params={"get": f"NAME,{','.join(codes)}", "for": "state:*", "key": key}, timeout=TIMEOUT)
        r.raise_for_status()
        header, *body = r.json()
        for row in body:
            rec = dict(zip(header, row))
            rows.append({"State": rec["NAME"], "Year": year, out_col: derive(rec)})
    return _save(pd.DataFrame(rows), out_file)


def fetch_census_county_population() -> int:
    key = _require_key("CENSUS_API_KEY", "Census Bureau")
    rows = []
    for year in range(2018, 2024):
        r = requests.get(f"https://api.census.gov/data/{year}/acs/acs5",
                          params={"get": "NAME,B01003_001E", "for": "county:*", "key": key}, timeout=TIMEOUT)
        r.raise_for_status()
        header, *body = r.json()
        for row in body:
            rec = dict(zip(header, row))
            county, state = rec["NAME"].split(", ", 1)
            rows.append({"County": county, "State": state, "Year": year, "Population": float(rec["B01003_001E"])})
    return _save(pd.DataFrame(rows), "census_county_population.csv")


YEARS_13 = [y for y in range(2010, 2024) if y != 2020]
YEARS_8 = [y for y in range(2015, 2024) if y != 2020]

CENSUS_REPORTS = [
    dict(label="Population", csv="census_population.csv",
         fetch=lambda: fetch_census_state(["B01003_001E"], lambda r: float(r["B01003_001E"]), "Population", "census_population.csv", YEARS_13)),
    dict(label="Household Income", csv="census_income.csv",
         fetch=lambda: fetch_census_state(["B19013_001E"], lambda r: float(r["B19013_001E"]), "Median Household Income", "census_income.csv", YEARS_13)),
    dict(label="County Population", csv="census_county_population.csv", fetch=fetch_census_county_population),
    dict(label="Poverty", csv="census_poverty.csv",
         fetch=lambda: fetch_census_state(["B17001_001E", "B17001_002E"],
                                           lambda r: float(r["B17001_002E"]) / float(r["B17001_001E"]) * 100,
                                           "Poverty Rate", "census_poverty.csv", YEARS_8)),
    dict(label="Unemployment", csv="census_unemployment.csv",
         fetch=lambda: fetch_census_state(["S2301_C04_001E"], lambda r: float(r["S2301_C04_001E"]), "Unemployment Rate", "census_unemployment.csv", YEARS_8, subject=True)),
    dict(label="Home Values", csv="census_home_value.csv",
         fetch=lambda: fetch_census_state(["B25077_001E"], lambda r: float(r["B25077_001E"]), "Median Home Value", "census_home_value.csv", YEARS_8)),
    dict(label="Education", csv="census_education.csv",
         fetch=lambda: fetch_census_state(["S1501_C02_015E"], lambda r: float(r["S1501_C02_015E"]), "Bachelors Degree Or Higher", "census_education.csv", YEARS_8, subject=True)),
    dict(label="Health Insurance", csv="census_uninsured.csv",
         fetch=lambda: fetch_census_state(["S2701_C05_001E"], lambda r: float(r["S2701_C05_001E"]), "Uninsured Rate", "census_uninsured.csv", YEARS_8, subject=True)),
    dict(label="Household Size", csv="census_household_size.csv",
         fetch=lambda: fetch_census_state(["B25010_001E"], lambda r: float(r["B25010_001E"]), "Avg Household Size", "census_household_size.csv", YEARS_8)),
    dict(label="Median Age", csv="census_median_age.csv",
         fetch=lambda: fetch_census_state(["B01002_001E"], lambda r: float(r["B01002_001E"]), "Median Age", "census_median_age.csv", YEARS_8)),
    dict(label="Disability", csv="census_disability.csv",
         fetch=lambda: fetch_census_state(["S1810_C03_001E"], lambda r: float(r["S1810_C03_001E"]), "Disability Rate", "census_disability.csv", YEARS_8, subject=True)),
    dict(label="Veterans", csv="census_veterans.csv",
         fetch=lambda: fetch_census_state(["S2101_C04_001E"], lambda r: float(r["S2101_C04_001E"]), "Veteran Rate", "census_veterans.csv", YEARS_8, subject=True)),
    dict(label="Foreign-Born Population", csv="census_foreign_born.csv",
         fetch=lambda: fetch_census_state(["B05002_001E", "B05002_013E"],
                                           lambda r: float(r["B05002_013E"]) / float(r["B05002_001E"]) * 100,
                                           "Foreign-Born Rate", "census_foreign_born.csv", YEARS_8)),
    dict(label="Rent", csv="census_rent.csv",
         fetch=lambda: fetch_census_state(["B25064_001E"], lambda r: float(r["B25064_001E"]), "Median Gross Rent", "census_rent.csv", YEARS_8)),
    dict(label="Homeownership", csv="census_homeownership.csv",
         fetch=lambda: fetch_census_state(["B25003_001E", "B25003_002E"],
                                           lambda r: float(r["B25003_002E"]) / float(r["B25003_001E"]) * 100,
                                           "Homeownership Rate", "census_homeownership.csv", YEARS_8)),
    dict(label="Commute Time", csv="census_commute_time.csv",
         fetch=lambda: fetch_census_state(["S0801_C01_046E"], lambda r: float(r["S0801_C01_046E"]), "Mean Commute Time", "census_commute_time.csv", YEARS_8, subject=True)),
    dict(label="Public Transit", csv="census_public_transit.csv",
         fetch=lambda: fetch_census_state(["S0801_C01_009E"], lambda r: float(r["S0801_C01_009E"]), "Public Transit Rate", "census_public_transit.csv", YEARS_8, subject=True)),
]


# ---------------------------------------------------------------------------
# Data.gov-cataloged sources (7 reports, each its own publisher/API)
# ---------------------------------------------------------------------------

def fetch_air_quality() -> int:
    frames = []
    for year in range(2015, 2025):
        r = requests.get(f"https://aqs.epa.gov/aqsweb/airdata/annual_aqi_by_county_{year}.zip", timeout=TIMEOUT)
        r.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
            name = zf.namelist()[0]
            with zf.open(name) as f:
                frames.append(pd.read_csv(f))
    return _save(pd.concat(frames, ignore_index=True), "air_quality_by_county.csv")


def fetch_electric_vehicles() -> int:
    r = requests.get("https://data.wa.gov/api/views/f6w7-q2d2/rows.csv", params={"accessType": "DOWNLOAD"}, timeout=TIMEOUT)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    cols = ["County", "State", "Model Year", "Make", "Electric Vehicle Type", "Electric Range"]
    df = df[cols][df["State"] == "WA"].dropna(subset=["County", "Model Year"])
    return _save(df, "ev_population.csv")


def fetch_powerball() -> int:
    r = requests.get("https://data.ny.gov/api/views/d6yy-54nr/rows.csv", params={"accessType": "DOWNLOAD"}, timeout=TIMEOUT)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text)).dropna(subset=["Multiplier"])
    return _save(df, "powerball.csv")


def fetch_baby_names() -> int:
    raise RuntimeError(BABY_NAMES_MANUAL_NOTE)


BABY_NAMES_MANUAL_NOTE = ("SSA blocks scripted downloads of names.zip (its WAF rejects non-browser "
                           "requests), refresh manually via a browser and replace data/baby_names.csv.")


def fetch_la_crime() -> int:
    query = ("https://data.lacity.org/resource/2nrs-mtv8.csv"
             "?$select=area_name,date_extract_y(date_occ) as year,crm_cd_desc as crime_type,count(*) as incidents"
             "&$group=area_name,year,crm_cd_desc")
    r = requests.get(query, timeout=TIMEOUT)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    df.columns = ["Area", "Year", "Crime Type", "Incidents"]
    return _save(df, "la_crime.csv")


def fetch_nyc_collisions() -> int:
    query = ("https://data.cityofnewyork.us/resource/h9gi-nx95.csv"
             "?$select=borough,date_extract_y(crash_date) as year,count(*) as crashes,sum(number_of_persons_injured) as injuries"
             "&$where=borough IS NOT NULL&$group=borough,year")
    r = requests.get(query, timeout=TIMEOUT)
    r.raise_for_status()
    return _save(pd.read_csv(io.StringIO(r.text)), "nyc_collisions.csv")


def fetch_chicago_crime() -> int:
    query = ("https://data.cityofchicago.org/resource/ijzp-q8t2.csv"
             "?$select=primary_type as crime_type,year,count(*) as incidents&$group=primary_type,year")
    r = requests.get(query, timeout=TIMEOUT)
    r.raise_for_status()
    return _save(pd.read_csv(io.StringIO(r.text)), "chicago_crime.csv")


DATA_GOV_REPORTS = [
    dict(label="Air Quality", csv="air_quality_by_county.csv", fetch=fetch_air_quality),
    dict(label="Electric Vehicles", csv="ev_population.csv", fetch=fetch_electric_vehicles),
    dict(label="Powerball", csv="powerball.csv", fetch=fetch_powerball),
    dict(label="Baby Names", csv="baby_names.csv", fetch=fetch_baby_names, manual_only=True, reason=BABY_NAMES_MANUAL_NOTE),
    dict(label="LA Crime", csv="la_crime.csv", fetch=fetch_la_crime),
    dict(label="NYC Collisions", csv="nyc_collisions.csv", fetch=fetch_nyc_collisions),
    dict(label="Chicago Crime", csv="chicago_crime.csv", fetch=fetch_chicago_crime),
]


# ---------------------------------------------------------------------------
# US Treasury (1 report)
# ---------------------------------------------------------------------------

def fetch_treasury_debt() -> int:
    r = requests.get("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_to_penny",
                      params={"filter": "record_calendar_month:eq:12", "sort": "-record_date", "page[size]": 10000}, timeout=TIMEOUT)
    r.raise_for_status()
    df = pd.DataFrame(r.json()["data"])
    df["record_date"] = pd.to_datetime(df["record_date"])
    df["Year"] = df["record_date"].dt.year
    df = df[(df["Year"] >= 2010) & (df["Year"] <= 2025)]
    latest = df.sort_values("record_date").groupby("Year").tail(1)
    rows = []
    for _, row in latest.iterrows():
        rows.append({"Year": row["Year"], "Debt Category": "Debt Held by the Public", "Amount (Billions)": float(row["debt_held_public_amt"]) / 1e9})
        rows.append({"Year": row["Year"], "Debt Category": "Intragovernmental Holdings", "Amount (Billions)": float(row["intragov_hold_amt"]) / 1e9})
    return _save(pd.DataFrame(rows), "treasury_debt.csv")


TREASURY_REPORTS = [dict(label="Treasury Debt", csv="treasury_debt.csv", fetch=fetch_treasury_debt)]


# ---------------------------------------------------------------------------
# World Bank Open Data (5 reports, no key required)
# ---------------------------------------------------------------------------

def fetch_worldbank(indicator: str, measure: str, out_file: str, start=2010, end=2023) -> int:
    r = requests.get(f"https://api.worldbank.org/v2/country/{';'.join(WB_COUNTRIES)}/indicator/{indicator}",
                      params={"format": "json", "per_page": 20000, "date": f"{start}:{end}"}, timeout=TIMEOUT)
    r.raise_for_status()
    rows = r.json()[1] or []
    df = pd.DataFrame([{"Country": row["country"]["value"], "Year": int(row["date"]), measure: row["value"]}
                        for row in rows if row["value"] is not None]).drop_duplicates(subset=["Country", "Year"])
    return _save(df, out_file)


WORLDBANK_REPORTS = [
    dict(label="GDP per Capita", csv="worldbank_gdp_per_capita.csv",
         fetch=lambda: fetch_worldbank("NY.GDP.PCAP.CD", "GDP per Capita", "worldbank_gdp_per_capita.csv")),
    dict(label="World Population", csv="worldbank_population.csv",
         fetch=lambda: fetch_worldbank("SP.POP.TOTL", "Population", "worldbank_population.csv")),
    dict(label="Life Expectancy", csv="worldbank_life_expectancy.csv",
         fetch=lambda: fetch_worldbank("SP.DYN.LE00.IN", "Life Expectancy", "worldbank_life_expectancy.csv")),
    dict(label="Primary Enrollment", csv="worldbank_primary_enrollment.csv",
         fetch=lambda: fetch_worldbank("SE.PRM.ENRR", "Primary Enrollment Rate", "worldbank_primary_enrollment.csv")),
    dict(label="CO2 Emissions", csv="worldbank_co2_emissions.csv",
         fetch=lambda: fetch_worldbank("EN.GHG.CO2.PC.CE.AR5", "CO2 Emissions per Capita", "worldbank_co2_emissions.csv")),
]


# ---------------------------------------------------------------------------
# WHO Global Health Observatory (5 reports, no key required)
# ---------------------------------------------------------------------------

def _wb_country_names() -> dict:
    r = requests.get("https://api.worldbank.org/v2/country", params={"format": "json", "per_page": 300}, timeout=TIMEOUT)
    r.raise_for_status()
    return {c["id"]: c["name"] for c in r.json()[1] if c["id"] in WB_COUNTRIES}


def fetch_gho(indicator: str, measure: str, out_file: str, extra_filter: str = "", start=2010, end=2023) -> int:
    name_map = _wb_country_names()
    filt = f"SpatialDimType eq 'COUNTRY' and TimeDim ge {start} and TimeDim le {end}"
    if extra_filter:
        filt += f" and {extra_filter}"
    r = requests.get(f"https://ghoapi.azureedge.net/api/{indicator}", params={"$filter": filt}, timeout=TIMEOUT)
    r.raise_for_status()
    rows = r.json().get("value", [])
    df = pd.DataFrame([{"Country": name_map[row["SpatialDim"]], "Year": row["TimeDim"], measure: row["NumericValue"]}
                        for row in rows if row["SpatialDim"] in name_map and row["NumericValue"] is not None])
    df = df.drop_duplicates(subset=["Country", "Year"])
    return _save(df, out_file)


WHO_REPORTS = [
    dict(label="Maternal Mortality", csv="who_maternal_mortality.csv",
         fetch=lambda: fetch_gho("MDG_0000000026", "Maternal Mortality Ratio", "who_maternal_mortality.csv")),
    dict(label="TB Treatment Coverage", csv="who_tb_treatment_coverage.csv",
         fetch=lambda: fetch_gho("TB_1", "TB Treatment Coverage", "who_tb_treatment_coverage.csv")),
    dict(label="Measles Vaccine Coverage", csv="who_measles_vaccine_coverage.csv",
         fetch=lambda: fetch_gho("WHS8_110", "Measles Vaccine Coverage", "who_measles_vaccine_coverage.csv")),
    dict(label="Physicians Density", csv="who_physicians_density.csv",
         fetch=lambda: fetch_gho("HWF_0001", "Physicians per 10000", "who_physicians_density.csv")),
    dict(label="NCD Mortality Risk", csv="who_ncd_mortality_risk.csv",
         fetch=lambda: fetch_gho("NCDMORT3070", "NCD Premature Mortality Risk", "who_ncd_mortality_risk.csv", extra_filter="Dim1 eq 'SEX_BTSX'")),
]


# ---------------------------------------------------------------------------
# US Bureau of Labor Statistics (5 reports, works keyless, rate-limited)
# ---------------------------------------------------------------------------

def fetch_bls(series: dict, measure: str, out_file: str, start=2015, end=2024) -> int:
    payload = {"seriesid": list(series.keys()), "startyear": str(start), "endyear": str(end)}
    key = os.environ.get("BLS_API_KEY")
    if key:
        payload["registrationkey"] = key
    r = requests.post("https://api.bls.gov/publicAPI/v2/timeseries/data/", json=payload, timeout=TIMEOUT)
    r.raise_for_status()
    result = r.json()
    if result["status"] != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS API error: {result.get('message')}")
    records = []
    for s in result["Results"]["series"]:
        label = series[s["seriesID"]]
        by_year = {}
        for point in s["data"]:
            if point["year"] not in by_year or point["period"] in ("M12", "Q04"):
                by_year[point["year"]] = point["value"]
        for year, value in by_year.items():
            records.append({"Category": label, "Year": int(year), measure: float(value)})
    return _save(pd.DataFrame(records).drop_duplicates(subset=["Category", "Year"]), out_file)


BLS_REPORTS = [
    dict(label="Unemployment by Group", csv="bls_unemployment_by_group.csv",
         fetch=lambda: fetch_bls({"LNS14000000": "Total", "LNS14000001": "Men (20+)", "LNS14000002": "Women (20+)",
                                   "LNS14000012": "Teenagers (16-19)", "LNS14000003": "White", "LNS14000006": "Black",
                                   "LNS14000009": "Hispanic or Latino"}, "Unemployment Rate", "bls_unemployment_by_group.csv")),
    dict(label="CPI by Category", csv="bls_cpi_by_category.csv",
         fetch=lambda: fetch_bls({"CUUR0000SA0": "All Items", "CUUR0000SAF1": "Food", "CUUR0000SAH1": "Shelter",
                                   "CUUR0000SETB01": "Gasoline", "CUUR0000SAM": "Medical Care", "CUUR0000SAA": "Apparel"},
                                  "CPI Index", "bls_cpi_by_category.csv")),
    dict(label="Employment by Sector", csv="bls_employment_by_sector.csv",
         fetch=lambda: fetch_bls({"CES0500000001": "Total Private", "CES2000000001": "Construction", "CES3000000001": "Manufacturing",
                                   "CES6000000001": "Education and Health Services", "CES7000000001": "Leisure and Hospitality"},
                                  "Employment (Thousands)", "bls_employment_by_sector.csv")),
    dict(label="Earnings by Sector", csv="bls_earnings_by_sector.csv",
         fetch=lambda: fetch_bls({"CES0500000003": "Total Private", "CES2000000003": "Construction", "CES3000000003": "Manufacturing",
                                   "CES6000000003": "Education and Health Services", "CES7000000003": "Leisure and Hospitality"},
                                  "Average Hourly Earnings", "bls_earnings_by_sector.csv")),
    dict(label="Productivity by Sector", csv="bls_productivity_by_sector.csv",
         fetch=lambda: fetch_bls({"PRS85006092": "Nonfarm Business", "PRS31006092": "Manufacturing",
                                   "PRS32006092": "Durable Manufacturing", "PRS33006092": "Nondurable Manufacturing"},
                                  "Productivity YoY Change", "bls_productivity_by_sector.csv")),
]


SOURCES = [
    dict(group="Data.gov", reports=DATA_GOV_REPORTS),
    dict(group="US Census Bureau", reports=CENSUS_REPORTS, needs_key="CENSUS_API_KEY"),
    dict(group="US Treasury", reports=TREASURY_REPORTS),
    dict(group="World Bank Open Data", reports=WORLDBANK_REPORTS),
    dict(group="WHO Global Health Observatory", reports=WHO_REPORTS),
    dict(group="US Bureau of Labor Statistics", reports=BLS_REPORTS),
]

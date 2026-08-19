"""County Population report — Census Bureau ACS 5-Year Estimates, via the geography (county) endpoint."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/census_county_population.csv"
MEASURE = "Population"
CAT = "County"
TIME = "Year"
FILTER_POOL_SIZE = 500  # cap the compare dropdown when no state is selected; ~3,200 counties is too many to ship to the browser


@st.cache_data
def load_county_population_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.dropna(subset=["County", "State", "Year", MEASURE])
    df[CAT] = df["County"] + ", " + df["State"]
    return df


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], states: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if states:
        out = out[out["State"].isin(states)]
    return out


st.header("County Population")
st.caption("County-level population, ACS 5-Year Estimates 2018-2023 — US Census Bureau geography API (data.gov)")

df = load_county_population_data()
years = sorted(df[TIME].unique())
states = sorted(df["State"].unique())

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected_states = st.sidebar.multiselect("States (empty = all; narrows the county list below)", states)

all_time = filter_data(df, (years[0], years[-1]), selected_states)
filtered = filter_data(df, year_range, selected_states)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the state filter.")
    st.stop()

k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
cols = st.columns(5)
cols[0].metric("Total Population", f"{k['total']:,.0f}",
                delta=(f"{k['yoy_pct']:+.1f}% vs {k['prior']}" if k["yoy_pct"] is not None else None))
cols[1].metric("Most Populous County", k["top_cat"])
cols[2].metric("Avg County Population", f"{filtered[MEASURE].mean():,.0f}")
cols[3].metric("County-Year Records", f"{k['record_count']:,}")
cols[4].metric("Counties Covered", k["cat_count"])

left, right = st.columns([3, 2])
with left:
    st.subheader("Population Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top Counties by Population")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")

if selected_states:
    county_pool = sorted(all_time[CAT].unique())
else:
    county_pool = sorted(all_time.groupby(CAT)[MEASURE].sum().sort_values(ascending=False).head(FILTER_POOL_SIZE).index)

tab_compare, tab_table = st.tabs(["Compare Counties", "Data Table"])
with tab_compare:
    default_compare = county_pool[:2]
    compare_counties = st.multiselect("Choose counties to compare", county_pool, default=default_compare)
    if compare_counties:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_counties), use_container_width=True)
    else:
        st.info("Pick at least one county to compare.")
with tab_table:
    st.dataframe(
        filtered[[CAT, "State", "Year", MEASURE]].sort_values(["Year", MEASURE], ascending=[True, False]),
        use_container_width=True, height=380,
    )

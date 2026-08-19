"""Chicago Crime report — Chicago crime incidents by type and year, 2001-present."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/chicago_crime.csv"
MEASURE = "Incidents"
CAT = "Crime Type"
TIME = "Year"


@st.cache_data
def load_chicago_crime_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [CAT, TIME, MEASURE]
    df[CAT] = df[CAT].str.title()
    return df.dropna(subset=[CAT, TIME, MEASURE])


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], types: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if types:
        out = out[out[CAT].isin(types)]
    return out


st.header("Chicago Crime")
st.caption("Reported incidents by crime type and year, 2001-present — Chicago Police Department via data.cityofchicago.org (data.gov)")

df = load_chicago_crime_data()
years = sorted(df[TIME].unique())
types = sorted(df[CAT].unique())

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected_types = st.sidebar.multiselect("Crime types (empty = all)", types)

all_time = filter_data(df, (years[0], years[-1]), selected_types)
filtered = filter_data(df, year_range, selected_types)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the crime type filter.")
    st.stop()

k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
cols = st.columns(5)
cols[0].metric("Total Incidents", f"{k['total']:,.0f}",
                delta=(f"{k['yoy_pct']:+.1f}% vs {k['prior']}" if k["yoy_pct"] is not None else None), delta_color="inverse")
cols[1].metric("Top Crime Type", k["top_cat"])
cols[2].metric("Distinct Crime Types", k["cat_count"])
cols[3].metric("Type-Year Records", f"{k['record_count']:,}")
cols[4].metric("Years Covered", len(years))

left, right = st.columns([3, 2])
with left:
    st.subheader("Incidents Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top Crime Types")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")

tab_compare, tab_table = st.tabs(["Compare Crime Types", "Data Table"])
with tab_compare:
    default_compare = (selected_types or types)[:2]
    compare_types = st.multiselect("Choose crime types to compare", types, default=default_compare)
    if compare_types:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_types), use_container_width=True)
    else:
        st.info("Pick at least one crime type to compare.")
with tab_table:
    st.dataframe(
        filtered.sort_values(["Year", MEASURE], ascending=[True, False]),
        use_container_width=True, height=380,
    )

"""NYC Collisions report — NYC Motor Vehicle Collisions, injuries by borough and year."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/nyc_collisions.csv"
MEASURE = "Injuries"
CAT = "Borough"
TIME = "Year"


@st.cache_data
def load_nyc_collisions_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = ["Borough", "Year", "Crashes", MEASURE]
    df["Borough"] = df["Borough"].str.title()
    return df.dropna(subset=["Borough", "Year", MEASURE])


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], boroughs: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if boroughs:
        out = out[out[CAT].isin(boroughs)]
    return out


st.header("NYC Collisions")
st.caption("Motor vehicle collision injuries by borough and year, 2012-present — NYPD via data.cityofnewyork.us (data.gov)")

df = load_nyc_collisions_data()
years = sorted(df[TIME].unique())
boroughs = sorted(df[CAT].unique())

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected_boroughs = st.sidebar.multiselect("Boroughs (empty = all)", boroughs)

all_time = filter_data(df, (years[0], years[-1]), selected_boroughs)
filtered = filter_data(df, year_range, selected_boroughs)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the borough filter.")
    st.stop()

k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
cols = st.columns(5)
cols[0].metric("Total Injuries", f"{k['total']:,.0f}",
                delta=(f"{k['yoy_pct']:+.1f}% vs {k['prior']}" if k["yoy_pct"] is not None else None), delta_color="inverse")
cols[1].metric("Total Crashes", f"{filtered['Crashes'].sum():,.0f}")
cols[2].metric("Most Injuries", k["top_cat"])
cols[3].metric("Borough-Year Records", f"{k['record_count']:,}")
cols[4].metric("Boroughs Covered", k["cat_count"])

left, right = st.columns([3, 2])
with left:
    st.subheader("Injuries Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top Boroughs by Injuries")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")

tab_compare, tab_table = st.tabs(["Compare Boroughs", "Data Table"])
with tab_compare:
    default_compare = (selected_boroughs or boroughs)[:2]
    compare_boroughs = st.multiselect("Choose boroughs to compare", boroughs, default=default_compare)
    if compare_boroughs:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_boroughs), use_container_width=True)
    else:
        st.info("Pick at least one borough to compare.")
with tab_table:
    st.dataframe(
        filtered.sort_values(["Year", MEASURE], ascending=[True, False]),
        use_container_width=True, height=380,
    )

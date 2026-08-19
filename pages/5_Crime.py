"""Crime report — LA Crime Data from 2020 to Present (LAPD, via data.lacity.org)."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/la_crime.csv"
MEASURE = "Incidents"
CAT = "Area"
TIME = "Year"


@st.cache_data
def load_crime_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df.dropna(subset=["Area", "Year", "Incidents"])


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], areas: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if areas:
        out = out[out[CAT].isin(areas)]
    return out


st.header("LA Crime")
st.caption("Reported incidents by LAPD area and year, 2020-present — data.lacity.org (data.gov)")

df = load_crime_data()
years = sorted(df[TIME].unique())
areas = sorted(df[CAT].unique())

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected_areas = st.sidebar.multiselect("LAPD areas (empty = all)", areas)

all_time = filter_data(df, (years[0], years[-1]), selected_areas)
filtered = filter_data(df, year_range, selected_areas)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the area filter.")
    st.stop()

k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
cols = st.columns(5)
cols[0].metric("Total Incidents", f"{k['total']:,.0f}",
                delta=(f"{k['yoy_pct']:+.1f}% vs {k['prior']}" if k["yoy_pct"] is not None else None))
cols[1].metric("Top Crime Type", filtered.groupby("Crime Type")[MEASURE].sum().idxmax())
cols[2].metric("Top Area", k["top_cat"])
cols[3].metric("Area-Year-Type Records", f"{k['record_count']:,}")
cols[4].metric("Areas Covered", k["cat_count"])

left, right = st.columns([3, 2])
with left:
    st.subheader("Incidents Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top Areas by Incidents")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")

tab_compare, tab_table = st.tabs(["Compare Areas", "Data Table"])
with tab_compare:
    default_compare = (selected_areas or areas)[:2]
    compare_areas = st.multiselect("Choose areas to compare", areas, default=default_compare)
    if compare_areas:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_areas), use_container_width=True)
    else:
        st.info("Pick at least one area to compare.")
with tab_table:
    st.dataframe(
        filtered.sort_values(["Year", MEASURE], ascending=[True, False]),
        use_container_width=True, height=380,
    )

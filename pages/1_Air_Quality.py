"""Air Quality report — EPA Annual AQI by County, 2015-2024."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/air_quality_by_county.csv"
EXCLUDED_STATES = {"Country Of Mexico"}  # not a US state; single border monitor
UNHEALTHY_COLS = [
    "Unhealthy for Sensitive Groups Days",
    "Unhealthy Days",
    "Very Unhealthy Days",
    "Hazardous Days",
]
MEASURE = "Unhealthy Air Days"
CAT = "State"
TIME = "Year"


@st.cache_data
def load_air_quality_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.dropna(subset=["State", "County", "Year"])
    df = df[~df["State"].isin(EXCLUDED_STATES)].copy()
    df[MEASURE] = df[UNHEALTHY_COLS].sum(axis=1)
    return df


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], states: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if states:
        out = out[out[CAT].isin(states)]
    return out


st.header("Air Quality")
st.caption("County-level Air Quality Index (AQI) trends, 2015-2024 — EPA Air Quality System (data.gov)")

df = load_air_quality_data()
years = sorted(df[TIME].unique())
states = sorted(df[CAT].unique())

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected_states = st.sidebar.multiselect("States (empty = all)", states)

all_time = filter_data(df, (years[0], years[-1]), selected_states)
filtered = filter_data(df, year_range, selected_states)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the state filter.")
    st.stop()

k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
cols = st.columns(5)
cols[0].metric("Total Unhealthy Air Days", f"{k['total']:,.0f}",
                delta=(f"{k['yoy_pct']:+.1f}% vs {k['prior']}" if k["yoy_pct"] is not None else None))
cols[1].metric("Avg Median AQI", f"{filtered['Median AQI'].mean():.0f}")
cols[2].metric("Top State (Unhealthy Days)", k["top_cat"])
cols[3].metric("County-Year Records", f"{k['record_count']:,}")
cols[4].metric("States Covered", k["cat_count"])

left, right = st.columns([3, 2])
with left:
    st.subheader("Unhealthy Air Days Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top States by Unhealthy Air Days")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")

tab_compare, tab_table = st.tabs(["Compare States", "Data Table"])
with tab_compare:
    default_compare = (selected_states or states)[:2]
    compare_states = st.multiselect("Choose states to compare", states, default=default_compare)
    if compare_states:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_states), use_container_width=True)
    else:
        st.info("Pick at least one state to compare.")
with tab_table:
    st.dataframe(
        filtered[["State", "County", "Year", "Median AQI", "Max AQI", MEASURE]].sort_values(["Year", "State"]),
        use_container_width=True, height=380,
    )

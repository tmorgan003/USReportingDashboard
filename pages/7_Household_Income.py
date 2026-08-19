"""Household Income report — Census Bureau ACS 1-Year Estimates, median household income by state and year."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/census_income.csv"
MEASURE = "Median Household Income"
CAT = "State"
TIME = "Year"


@st.cache_data
def load_household_income_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df.dropna(subset=["State", "Year", MEASURE])


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], states: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if states:
        out = out[out[CAT].isin(states)]
    return out


st.header("Household Income")
st.caption("Median household income by state, ACS 1-Year Estimates (2010-2023, 2020 unavailable) — US Census Bureau (data.gov)")

df = load_household_income_data()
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

# medians don't sum meaningfully across states, so the headline figure averages instead
k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
latest_avg = all_time.loc[all_time[TIME] == k["latest"], MEASURE].mean()
prior_avg = all_time.loc[all_time[TIME] == k["prior"], MEASURE].mean()
yoy_pct = ((latest_avg - prior_avg) / prior_avg * 100) if prior_avg else None

cols = st.columns(5)
cols[0].metric("Avg Median Household Income", f"${filtered[MEASURE].mean():,.0f}",
                delta=(f"{yoy_pct:+.1f}% vs {k['prior']}" if yoy_pct is not None else None))
cols[1].metric("Highest-Income State", k["top_cat"])
cols[2].metric("Lowest-Income State", filtered.groupby(CAT)[MEASURE].mean().idxmin())
cols[3].metric("State-Year Records", f"{k['record_count']:,}")
cols[4].metric("States Covered", k["cat_count"])

left, right = st.columns([3, 2])
with left:
    st.subheader("Income Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top States by Income")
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
        filtered.sort_values(["Year", MEASURE], ascending=[True, False]),
        use_container_width=True, height=380,
    )

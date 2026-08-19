"""Productivity by Sector report, US labor productivity, year-over-year percent change, by sector and year, US Bureau of Labor Statistics."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/bls_productivity_by_sector.csv"
MEASURE = "Productivity YoY Change"
CAT = "Category"
TIME = "Year"


@st.cache_data
def load_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df.dropna(subset=[CAT, TIME, MEASURE])


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], selected: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if selected:
        out = out[out[CAT].isin(selected)]
    return out


st.header("Productivity by Sector")
st.caption("US labor productivity, year-over-year % change (Q4), by sector, 2015-2024, US Bureau of Labor Statistics")

df = load_data()
years = sorted(df[TIME].unique())
cats = sorted(df[CAT].unique())

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected = st.sidebar.multiselect("Categories (empty = all)", cats)

all_time = filter_data(df, (years[0], years[-1]), selected)
filtered = filter_data(df, year_range, selected)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the category filter.")
    st.stop()

# a percent-change figure doesn't sum meaningfully across sectors, so the headline figure averages instead
k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
latest_avg = all_time.loc[all_time[TIME] == k["latest"], MEASURE].mean()
prior_avg = all_time.loc[all_time[TIME] == k["prior"], MEASURE].mean()
yoy_pct = ((latest_avg - prior_avg) / prior_avg * 100) if prior_avg else None

cols = st.columns(5)
cols[0].metric("Avg Productivity Change", f"{filtered[MEASURE].mean():+.1f}%",
                delta=(f"{yoy_pct:+.1f}% vs {k['prior']}" if yoy_pct is not None else None), delta_color="normal")
cols[1].metric("Fastest-Growing Sector", k["top_cat"])
cols[2].metric("Slowest-Growing Sector", filtered.groupby(CAT)[MEASURE].mean().idxmin())
cols[3].metric("Category-Year Records", f"{k['record_count']:,}")
cols[4].metric("Categories Covered", k["cat_count"])

left, right = st.columns([3, 2])
with left:
    st.subheader("Productivity YoY Change Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top Categories by Productivity YoY Change")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")

tab_compare, tab_table = st.tabs(["Compare Categories", "Data Table"])
with tab_compare:
    default_compare = (selected or cats)[:2]
    compare_selected = st.multiselect("Choose categories to compare", cats, default=default_compare)
    if compare_selected:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_selected), use_container_width=True)
    else:
        st.info("Pick at least one category to compare.")
with tab_table:
    st.dataframe(
        filtered.sort_values(["Year", MEASURE], ascending=[True, False]),
        use_container_width=True, height=380,
    )

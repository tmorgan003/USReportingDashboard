"""Treasury Debt report — US national debt by category and year, 1993-present."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/treasury_debt.csv"
MEASURE = "Amount (Billions)"
CAT = "Debt Category"
TIME = "Year"


@st.cache_data
def load_treasury_debt_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df.dropna(subset=[CAT, TIME, MEASURE])


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], categories: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if categories:
        out = out[out[CAT].isin(categories)]
    return out


st.header("Treasury Debt")
st.caption("US national debt (year-end) by category, 1993-present — US Treasury Fiscal Data API (data.gov)")

df = load_treasury_debt_data()
years = sorted(df[TIME].unique())
categories = sorted(df[CAT].unique())

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected_categories = st.sidebar.multiselect("Debt categories (empty = all)", categories)

all_time = filter_data(df, (years[0], years[-1]), selected_categories)
filtered = filter_data(df, year_range, selected_categories)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the category filter.")
    st.stop()

# debt is a stock, not a flow — summing it across years would produce a meaningless
# multi-year total, so the headline is the latest year-end snapshot instead
k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
latest_total = filtered.loc[filtered[TIME] == filtered[TIME].max(), MEASURE].sum()
cols = st.columns(5)
cols[0].metric("Latest Total Debt ($B)", f"{latest_total:,.0f}",
                delta=(f"{k['yoy_pct']:+.1f}% vs {k['prior']}" if k["yoy_pct"] is not None else None), delta_color="inverse")
cols[1].metric("Largest Category", k["top_cat"])
cols[2].metric("Years Covered", len(years))
cols[3].metric("Category-Year Records", f"{k['record_count']:,}")
cols[4].metric("Categories", k["cat_count"])

left, right = st.columns([3, 2])
with left:
    st.subheader("Debt Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Debt by Category")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")

tab_compare, tab_table = st.tabs(["Compare Categories", "Data Table"])
with tab_compare:
    default_compare = (selected_categories or categories)[:2]
    compare_categories = st.multiselect("Choose categories to compare", categories, default=default_compare)
    if compare_categories:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_categories), use_container_width=True)
    else:
        st.info("Pick at least one category to compare.")
with tab_table:
    st.dataframe(
        filtered.sort_values(["Year", MEASURE], ascending=[True, False]),
        use_container_width=True, height=380,
    )

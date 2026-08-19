"""Baby Names report — SSA Baby Names from Social Security Card Applications, National Data."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/baby_names.csv"
MEASURE = "Count"
CAT = "Name"
TIME = "Year"
FILTER_POOL_SIZE = 500  # cap the sidebar dropdown to the most common names; ~100k distinct names is too many to ship to the browser


@st.cache_data
def load_baby_names_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df.dropna(subset=["Name", "Year", "Count"])


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], names: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if names:
        out = out[out[CAT].isin(names)]
    return out


st.header("Baby Names")
st.caption("Names from Social Security card applications, 1880-present — SSA (data.gov)")

df = load_baby_names_data()
years = sorted(df[TIME].unique())
name_pool = df.groupby(CAT)[MEASURE].sum().sort_values(ascending=False).head(FILTER_POOL_SIZE).index.tolist()

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected_names = st.sidebar.multiselect(f"Names (empty = all; top {FILTER_POOL_SIZE} shown)", sorted(name_pool))

all_time = filter_data(df, (years[0], years[-1]), selected_names)
filtered = filter_data(df, year_range, selected_names)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the name filter.")
    st.stop()

k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
by_name = filtered.groupby(CAT)[MEASURE].sum()
most_unique_name, most_unique_count = by_name.idxmin(), by_name.min()

cols = st.columns(5)
cols[0].metric("Total Births", f"{k['total']:,.0f}",
                delta=(f"{k['yoy_pct']:+.1f}% vs {k['prior']}" if k["yoy_pct"] is not None else None))
cols[1].metric("Most Common Name", k["top_cat"])
cols[2].metric("Most Unique Name", most_unique_name, help=f"Lowest total births in the selected period ({most_unique_count:,.0f}) — SSA omits names given to fewer than 5 babies in a year.")
cols[3].metric("Distinct Names", f"{k['cat_count']:,}")
cols[4].metric("Name-Year Records", f"{k['record_count']:,}")

left, right = st.columns([3, 2])
with left:
    st.subheader("Births Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top Names by Births")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")
st.markdown(f"- **{most_unique_name}** is the rarest name in the selected period, with only **{most_unique_count:,.0f}** births.")

tab_compare, tab_table = st.tabs(["Compare Names", "Data Table"])
with tab_compare:
    default_compare = (selected_names or name_pool)[:2]
    compare_names = st.multiselect("Choose names to compare", sorted(name_pool), default=default_compare)
    if compare_names:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_names), use_container_width=True)
    else:
        st.info("Pick at least one name to compare.")
with tab_table:
    st.dataframe(
        filtered.sort_values(["Year", MEASURE], ascending=[True, False]),
        use_container_width=True, height=380,
    )

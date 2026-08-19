"""Powerball report — NY Lottery Powerball Winning Numbers, 2010-present."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/powerball.csv"
MEASURE = "Multiplier"
CAT = "Powerball Number"
TIME = "Year"


@st.cache_data
def load_powerball_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.dropna(subset=["Multiplier"])  # multiplier didn't exist for early draws
    df["Draw Date"] = pd.to_datetime(df["Draw Date"])
    df[TIME] = df["Draw Date"].dt.year
    df[CAT] = df["Winning Numbers"].str.split().str[-1]
    return df


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], numbers: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if numbers:
        out = out[out[CAT].isin(numbers)]
    return out


st.header("Powerball Drawings")
st.caption("NY Lottery Powerball winning numbers and Power Play multiplier, 2010-present — data.gov")

df = load_powerball_data()
years = sorted(df[TIME].unique())
numbers = sorted(df[CAT].unique(), key=int)

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected_numbers = st.sidebar.multiselect("Powerball numbers (empty = all)", numbers)

all_time = filter_data(df, (years[0], years[-1]), selected_numbers)
filtered = filter_data(df, year_range, selected_numbers)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the number filter.")
    st.stop()

k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
cols = st.columns(5)
cols[0].metric("Total Multiplier Sum", f"{k['total']:,.0f}",
                delta=(f"{k['yoy_pct']:+.1f}% vs {k['prior']}" if k["yoy_pct"] is not None else None))
cols[1].metric("Avg Multiplier", f"{filtered['Multiplier'].mean():.1f}x")
cols[2].metric("Top Powerball Number", k["top_cat"])
cols[3].metric("Drawings", f"{k['record_count']:,}")
cols[4].metric("Numbers Drawn", k["cat_count"])

left, right = st.columns([3, 2])
with left:
    st.subheader("Multiplier Total Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top Powerball Numbers by Multiplier Sum")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")

tab_compare, tab_table = st.tabs(["Compare Numbers", "Data Table"])
with tab_compare:
    default_compare = (selected_numbers or numbers)[:2]
    compare_numbers = st.multiselect("Choose Powerball numbers to compare", numbers, default=default_compare)
    if compare_numbers:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_numbers), use_container_width=True)
    else:
        st.info("Pick at least one number to compare.")
with tab_table:
    st.dataframe(
        filtered[["Draw Date", "Winning Numbers", CAT, "Multiplier"]].sort_values("Draw Date", ascending=False),
        use_container_width=True, height=380,
    )

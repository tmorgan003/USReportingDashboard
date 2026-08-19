"""Electric Vehicles report — WA State Electric Vehicle Population Data."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/ev_population.csv"
MEASURE = "Registrations"
CAT = "County"
TIME = "Model Year"
MIN_YEAR = 2010  # earlier years are sparse, pre-mainstream-EV outliers


@st.cache_data
def load_electric_vehicles_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.dropna(subset=["County", "Model Year"])
    df["Model Year"] = df["Model Year"].astype(int)
    df = df[df["Model Year"] >= MIN_YEAR]
    df[MEASURE] = 1
    return df


def filter_data(df: pd.DataFrame, time_range: tuple[int, int], counties: list[str]) -> pd.DataFrame:
    out = df[(df[TIME] >= time_range[0]) & (df[TIME] <= time_range[1])]
    if counties:
        out = out[out[CAT].isin(counties)]
    return out


st.header("Electric Vehicles")
st.caption("Washington State registered EV population by county and model year — WA State DOL (data.gov)")

df = load_electric_vehicles_data()
years = sorted(df[TIME].unique())
counties = sorted(df[CAT].unique())

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Model year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected_counties = st.sidebar.multiselect("Counties (empty = all)", counties)

all_time = filter_data(df, (years[0], years[-1]), selected_counties)
filtered = filter_data(df, year_range, selected_counties)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the county filter.")
    st.stop()

k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
cols = st.columns(5)
cols[0].metric("Total Registrations", f"{k['total']:,.0f}",
                delta=(f"{k['yoy_pct']:+.1f}% vs {k['prior']}" if k["yoy_pct"] is not None else None))
cols[1].metric("Avg Electric Range (mi)", f"{filtered['Electric Range'].replace(0, pd.NA).dropna().mean():.0f}")
cols[2].metric("Top County", k["top_cat"])
cols[3].metric("Vehicle Records", f"{k['record_count']:,}")
cols[4].metric("Counties Covered", k["cat_count"])

left, right = st.columns([3, 2])
with left:
    st.subheader("Registrations Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top Counties by Registrations")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")

tab_compare, tab_table = st.tabs(["Compare Counties", "Data Table"])
with tab_compare:
    default_compare = (selected_counties or counties)[:2]
    compare_counties = st.multiselect("Choose counties to compare", counties, default=default_compare)
    if compare_counties:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_counties), use_container_width=True)
    else:
        st.info("Pick at least one county to compare.")
with tab_table:
    st.dataframe(
        filtered[["County", "Model Year", "Make", "Electric Vehicle Type", "Electric Range"]].sort_values(["Model Year", "County"]),
        use_container_width=True, height=380,
    )

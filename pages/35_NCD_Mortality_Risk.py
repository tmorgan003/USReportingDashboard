"""NCD Mortality Risk report, probability of dying between age 30-70 from a major noncommunicable disease, by country and year, WHO Global Health Observatory."""
import pandas as pd
import streamlit as st

from common import build_category_chart, build_comparison_chart, build_trend_chart, compute_kpis, generate_insights

DATA_PATH = "data/who_ncd_mortality_risk.csv"
MEASURE = "NCD Premature Mortality Risk"
CAT = "Country"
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


st.header("NCD Mortality Risk")
st.caption("Probability (%) of premature death (age 30-70) from cardiovascular disease, cancer, diabetes, or chronic respiratory disease, 49 major countries, 2010-2023, WHO Global Health Observatory")

df = load_data()
years = sorted(df[TIME].unique())
cats = sorted(df[CAT].unique())

st.sidebar.header("Filters")
year_range = st.sidebar.slider("Year range", min_value=years[0], max_value=years[-1], value=(years[0], years[-1]))
selected = st.sidebar.multiselect("Countries (empty = all)", cats)

all_time = filter_data(df, (years[0], years[-1]), selected)
filtered = filter_data(df, year_range, selected)

if filtered.empty:
    st.warning("No data for the selected filters. Try widening the year range or clearing the country filter.")
    st.stop()

# a probability doesn't sum meaningfully across countries, so the headline figure averages instead
k = compute_kpis(filtered, all_time, TIME, CAT, MEASURE, year_range)
latest_avg = all_time.loc[all_time[TIME] == k["latest"], MEASURE].mean()
prior_avg = all_time.loc[all_time[TIME] == k["prior"], MEASURE].mean()
yoy_pct = ((latest_avg - prior_avg) / prior_avg * 100) if prior_avg else None

cols = st.columns(5)
cols[0].metric("Avg NCD Mortality Risk", f"{filtered[MEASURE].mean():.1f}%",
                delta=(f"{yoy_pct:+.1f}% vs {k['prior']}" if yoy_pct is not None else None), delta_color="inverse")
cols[1].metric("Highest NCD Mortality Risk", k["top_cat"])
cols[2].metric("Lowest NCD Mortality Risk", filtered.groupby(CAT)[MEASURE].mean().idxmin())
cols[3].metric("Country-Year Records", f"{k['record_count']:,}")
cols[4].metric("Countries Covered", k["cat_count"])

left, right = st.columns([3, 2])
with left:
    st.subheader("NCD Premature Mortality Risk Over Time")
    st.plotly_chart(build_trend_chart(filtered, TIME, MEASURE), use_container_width=True)
with right:
    st.subheader("Top Countries by NCD Premature Mortality Risk")
    st.plotly_chart(build_category_chart(filtered, CAT, MEASURE), use_container_width=True)

st.subheader("Insights")
for line in generate_insights(filtered, k, TIME, CAT, MEASURE, year_range):
    st.markdown(f"- {line}")

tab_compare, tab_table = st.tabs(["Compare Countries", "Data Table"])
with tab_compare:
    default_compare = (selected or cats)[:2]
    compare_selected = st.multiselect("Choose countries to compare", cats, default=default_compare)
    if compare_selected:
        st.plotly_chart(build_comparison_chart(all_time, TIME, CAT, MEASURE, compare_selected), use_container_width=True)
    else:
        st.info("Pick at least one country to compare.")
with tab_table:
    st.dataframe(
        filtered.sort_values(["Year", MEASURE], ascending=[True, False]),
        use_container_width=True, height=380,
    )

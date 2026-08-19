"""Shared chart/KPI/style helpers used by every report page."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# dataviz reference palette, dark-surface column (validated categorical order + hue), for chart data encoding only
CATEGORICAL = ["#3987e5", "#d95926", "#199e70", "#c98500", "#d55181", "#008300", "#9085e9", "#e66767"]
BLUE = "#3987e5"
MUTED = "#c3c2b7"
ACCENT = "#e66767"
SURFACE = "#1a1a19"
GRID = "#2c2c2a"

# confirmed brand palette (PRODUCT.md), for product-identity color, e.g. nav wayfinding.
# #086788 and #694d75 are lightened from the brand hex (kept hue, raised lightness) to clear
# 3:1 contrast against the dark sidebar surface (#1a1a19); the other three pass as given.
NAV_CATEGORY_COLORS = {
    "Population & Society": "#f1ecce",
    "Economy & Housing": "#439775",
    "Environment": "#09769b",
    "Transportation": "#da4167",
    "Public Safety": "#825f91",
    "Federal Finance": "#439775",
    "Just for Fun": "#da4167",
    "International Development": "#09769b",
    "Global Health": "#825f91",
    "Labor & Prices": "#f1ecce",
}


def inject_style() -> None:
    st.markdown(
        """
        <style>
        .app-header {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            font-size: 2.5rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: -0.02em;
            padding-bottom: 1rem;
            margin-bottom: 2.25rem;
            border-bottom: 4px solid #e66767;
        }
        .app-header .icon { font-size: 2.75rem; line-height: 1; }
        [data-testid="stCaptionContainer"] {
            text-transform: uppercase;
            letter-spacing: 0.08em;
            font-size: 0.85em;
        }
        [data-testid="stMetricLabel"] {
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-size: 0.8em;
        }
        h2, h3 {
            text-transform: uppercase;
            letter-spacing: -0.01em;
        }
        /* cap the nav list's height so Filters (rendered below it by each page)
           stays within reach instead of being pushed down by a big expanded category */
        [data-testid="stSidebarNav"] {
            max-height: 42vh;
            overflow-y: auto;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        '<div class="app-header"><span class="icon">📊</span><span>US Reporting Dashboard</span></div>',
        unsafe_allow_html=True,
    )


def inject_nav_colors() -> None:
    """Color each sidebar nav section by category, for wayfinding.

    Scoped by position (nth-child) within stSidebarNavItems rather than a class, since
    Streamlit's nav DOM exposes no per-category hook. Position 1 is the ungrouped Home
    page; NAV_CATEGORY_COLORS' insertion order must match the section order in Home.py's
    st.navigation call.
    """
    rules = []
    for i, (_category, color) in enumerate(NAV_CATEGORY_COLORS.items(), start=2):
        scope = f'[data-testid="stSidebarNavItems"] > *:nth-child({i})'
        rules.append(f'{scope} header {{ color: {color}; }}')
        rules.append(f'{scope} [data-testid="stSidebarNavLink"] {{ position: relative; padding-left: 1.6rem; }}')
        rules.append(
            f'{scope} [data-testid="stSidebarNavLink"]::before {{'
            f' content: ""; position: absolute; left: 0.7rem; top: 50%;'
            f' transform: translateY(-50%); width: 6px; height: 6px; border-radius: 50%;'
            f' background: {color}; }}'
        )
        rules.append(f'{scope} [data-testid="stSidebarNavLink"][aria-current]::before {{ width: 8px; height: 8px; }}')
    st.markdown(f"<style>{' '.join(rules)}</style>", unsafe_allow_html=True)


def _darken(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#ffffff",
        xaxis=dict(gridcolor=GRID, linecolor=GRID),
        yaxis=dict(gridcolor=GRID, linecolor=GRID),
    )
    return fig


def top_n_with_other(df: pd.DataFrame, cat_col: str, measure_col: str, top_n: int = 10) -> pd.DataFrame:
    by_cat = df.groupby(cat_col, as_index=False)[measure_col].sum().sort_values(measure_col, ascending=False)
    top = by_cat.head(top_n)
    other_total = by_cat.iloc[top_n:][measure_col].sum()
    if other_total > 0:
        top = pd.concat([top, pd.DataFrame([{cat_col: "Other", measure_col: other_total}])])
    return top


def build_trend_chart(df: pd.DataFrame, time_col: str, measure_col: str) -> go.Figure:
    trend = df.groupby(time_col, as_index=False)[measure_col].sum()
    fig = px.line(trend, x=time_col, y=measure_col, markers=True)
    fig.update_traces(line_color=BLUE, marker=dict(size=8, color=BLUE))
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=320)
    return _darken(fig)


def build_category_chart(df: pd.DataFrame, cat_col: str, measure_col: str, top_n: int = 10) -> go.Figure:
    top = top_n_with_other(df, cat_col, measure_col, top_n)
    colors = [MUTED if v == "Other" else BLUE for v in top[cat_col]]
    fig = px.bar(top, x=measure_col, y=cat_col, orientation="h")
    fig.update_traces(marker_color=colors)
    fig.update_layout(yaxis=dict(categoryorder="total ascending"), margin=dict(t=10, b=10, l=10, r=10), height=380)
    return _darken(fig)


def build_comparison_chart(df: pd.DataFrame, time_col: str, cat_col: str, measure_col: str, selected: list[str]) -> go.Figure:
    subset = df[df[cat_col].isin(selected)]
    trend = subset.groupby([time_col, cat_col], as_index=False)[measure_col].sum()
    fig = px.line(trend, x=time_col, y=measure_col, color=cat_col, markers=True, color_discrete_sequence=CATEGORICAL)
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=380)
    return _darken(fig)


def compute_kpis(df: pd.DataFrame, all_time_df: pd.DataFrame, time_col: str, cat_col: str, measure_col: str, time_range: tuple[int, int]) -> dict:
    total = df[measure_col].sum()
    record_count = len(df)
    cat_count = df[cat_col].nunique()
    top_cat = df.groupby(cat_col)[measure_col].sum().idxmax() if len(df) else "N/A"

    latest, prior = time_range[1], time_range[1] - 1
    latest_total = all_time_df.loc[all_time_df[time_col] == latest, measure_col].sum()
    prior_total = all_time_df.loc[all_time_df[time_col] == prior, measure_col].sum()
    yoy_pct = ((latest_total - prior_total) / prior_total * 100) if prior_total else None

    return dict(total=total, record_count=record_count, cat_count=cat_count, top_cat=top_cat,
                yoy_pct=yoy_pct, latest=latest, prior=prior)


def generate_insights(df: pd.DataFrame, k: dict, time_col: str, cat_col: str, measure_col: str, time_range: tuple[int, int]) -> list[str]:
    insights = []
    if k["yoy_pct"] is not None:
        direction = "up" if k["yoy_pct"] >= 0 else "down"
        insights.append(f"{measure_col} was **{direction} {abs(k['yoy_pct']):.1f}%** in {k['latest']} vs {k['prior']}.")
    if k["total"] > 0:
        top_share = df.groupby(cat_col)[measure_col].sum().max() / k["total"] * 100
        insights.append(f"**{k['top_cat']}** accounts for **{top_share:.1f}%** of {measure_col.lower()} in the selected period.")
    first_year, last_year = time_range
    first_total = df.loc[df[time_col] == first_year, measure_col].sum()
    last_total = df.loc[df[time_col] == last_year, measure_col].sum()
    if first_year != last_year and first_total > 0:
        change = (last_total - first_total) / first_total * 100
        direction = "grew" if change >= 0 else "fell"
        insights.append(f"From {first_year} to {last_year}, {measure_col.lower()} {direction} **{abs(change):.1f}%** across the selected categories.")
    return insights

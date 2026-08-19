"""Home — landing page content, listed via st.navigation in Home.py (the router)."""
import streamlit as st

st.caption("Business-style KPI dashboards built from public datasets on data.gov and the US Census Bureau")

st.markdown("""
Pick a report from the sidebar, grouped by category:

- **Population & Society** — Baby Names, County Population, Disability, Education, Foreign-Born Population, Health Insurance, Household Size, Median Age, Population, Veterans
- **Economy & Housing** — Home Values, Homeownership, Household Income, Poverty, Rent, Unemployment
- **Environment** — Air Quality
- **Transportation** — Commute Time, Electric Vehicles, Public Transit
- **Public Safety** — Chicago Crime, LA Crime, NYC Collisions
- **Federal Finance** — Treasury Debt
- **Just for Fun** — Powerball

Each report has its own filters, KPIs, trend and breakdown charts, a comparison view, and
auto-generated insights. See `SOURCES.md` for exact data sources.
""")

"""Home, landing page content, listed via st.navigation in Home.py (the router)."""
import streamlit as st

st.caption("Business-style KPI dashboards built from public datasets: data.gov, the US Census Bureau, the US Treasury, World Bank Open Data, the WHO Global Health Observatory, and the US Bureau of Labor Statistics")

st.markdown("""
Pick a report from the sidebar, grouped by category:

- **Population & Society**: Baby Names, County Population, Disability, Education, Foreign-Born Population, Health Insurance, Household Size, Median Age, Population, Veterans
- **Economy & Housing**: Home Values, Homeownership, Household Income, Poverty, Rent, Unemployment
- **Environment**: Air Quality
- **Transportation**: Commute Time, Electric Vehicles, Public Transit
- **Public Safety**: Chicago Crime, LA Crime, NYC Collisions
- **Federal Finance**: Treasury Debt
- **Just for Fun**: Powerball
- **International Development**: CO2 Emissions, GDP per Capita, Life Expectancy, Primary Enrollment, World Population
- **Global Health**: Maternal Mortality, Measles Vaccine Coverage, NCD Mortality Risk, Physicians Density, TB Treatment Coverage
- **Labor & Prices**: CPI by Category, Earnings by Sector, Employment by Sector, Productivity by Sector, Unemployment by Group

Each report has its own filters, KPIs, trend and breakdown charts, a comparison view, and
auto-generated insights. See `SOURCES.md` for exact data sources, and the **Settings** page to
refresh a report's data straight from its source API.
""")

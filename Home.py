"""US Reporting Dashboard, entry point. Sets up the categorized nav and dispatches to pages/."""
import streamlit as st

from common import inject_nav_colors, inject_style, render_header

st.set_page_config(page_title="US Reporting Dashboard", layout="wide")
inject_style()
render_header()
inject_nav_colors()

pg = st.navigation(expanded=True, pages={
    "": [
        st.Page("pages/0_Overview.py", title="Home", default=True),
        st.Page("pages/41_Settings.py", title="Settings"),
    ],
    "Population & Society": [
        st.Page("pages/4_Baby_Names.py", title="Baby Names"),
        st.Page("pages/8_County_Population.py", title="County Population"),
        st.Page("pages/16_Disability.py", title="Disability"),
        st.Page("pages/12_Education.py", title="Education"),
        st.Page("pages/18_Foreign_Born.py", title="Foreign-Born Population"),
        st.Page("pages/13_Health_Insurance.py", title="Health Insurance"),
        st.Page("pages/14_Household_Size.py", title="Household Size"),
        st.Page("pages/15_Median_Age.py", title="Median Age"),
        st.Page("pages/6_Population.py", title="Population"),
        st.Page("pages/17_Veterans.py", title="Veterans"),
    ],
    "Economy & Housing": [
        st.Page("pages/11_Home_Values.py", title="Home Values"),
        st.Page("pages/20_Homeownership.py", title="Homeownership"),
        st.Page("pages/7_Household_Income.py", title="Household Income"),
        st.Page("pages/9_Poverty.py", title="Poverty"),
        st.Page("pages/19_Rent.py", title="Rent"),
        st.Page("pages/10_Unemployment.py", title="Unemployment"),
    ],
    "Environment": [st.Page("pages/1_Air_Quality.py", title="Air Quality")],
    "Transportation": [
        st.Page("pages/21_Commute_Time.py", title="Commute Time"),
        st.Page("pages/2_Electric_Vehicles.py", title="Electric Vehicles"),
        st.Page("pages/22_Public_Transit.py", title="Public Transit"),
    ],
    "Public Safety": [
        st.Page("pages/24_Chicago_Crime.py", title="Chicago Crime"),
        st.Page("pages/5_Crime.py", title="LA Crime"),
        st.Page("pages/23_NYC_Collisions.py", title="NYC Collisions"),
    ],
    "Federal Finance": [st.Page("pages/25_Treasury_Debt.py", title="Treasury Debt")],
    "Just for Fun": [st.Page("pages/3_Powerball.py", title="Powerball")],
    "International Development": [
        st.Page("pages/30_CO2_Emissions.py", title="CO2 Emissions"),
        st.Page("pages/26_GDP_per_Capita.py", title="GDP per Capita"),
        st.Page("pages/28_Life_Expectancy.py", title="Life Expectancy"),
        st.Page("pages/29_Primary_Enrollment.py", title="Primary Enrollment"),
        st.Page("pages/27_World_Population.py", title="World Population"),
    ],
    "Global Health": [
        st.Page("pages/31_Maternal_Mortality.py", title="Maternal Mortality"),
        st.Page("pages/33_Measles_Vaccine_Coverage.py", title="Measles Vaccine Coverage"),
        st.Page("pages/35_NCD_Mortality_Risk.py", title="NCD Mortality Risk"),
        st.Page("pages/34_Physicians_Density.py", title="Physicians Density"),
        st.Page("pages/32_TB_Treatment_Coverage.py", title="TB Treatment Coverage"),
    ],
    "Labor & Prices": [
        st.Page("pages/37_BLS_CPI_by_Category.py", title="CPI by Category"),
        st.Page("pages/39_BLS_Earnings_by_Sector.py", title="Earnings by Sector"),
        st.Page("pages/38_BLS_Employment_by_Sector.py", title="Employment by Sector"),
        st.Page("pages/40_BLS_Productivity_by_Sector.py", title="Productivity by Sector"),
        st.Page("pages/36_BLS_Unemployment_by_Group.py", title="Unemployment by Group"),
    ],
})
pg.run()

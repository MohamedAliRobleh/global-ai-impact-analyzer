import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Global AI Impact Analyzer",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Global AI Impact Analyzer")
st.markdown("Analyzing economic indicators related to digital adoption and AI readiness — powered by the **World Bank Open Data API**")

# Sidebar
st.sidebar.header("Settings")

COUNTRIES = {
    "Canada": "CA",
    "Djibouti": "DJ",
    "Kenya": "KE",
    "Senegal": "SN",
    "Ethiopia": "ET",
    "France": "FR",
    "United States": "US",
    "Rwanda": "RW",
}

selected_countries = st.sidebar.multiselect(
    "Select countries",
    options=list(COUNTRIES.keys()),
    default=["Canada", "Djibouti", "Kenya", "Senegal", "Ethiopia"]
)

start_year = st.sidebar.slider("Start year", 2000, 2020, 2010)
end_year = st.sidebar.slider("End year", 2015, 2023, 2023)

INDICATORS = {
    "Internet Users (% of population)": ("IT.NET.USER.ZS", "%"),
    "GDP per Capita (USD)": ("NY.GDP.PCAP.CD", "USD"),
    "High-Tech Exports (% of manufactured exports)": ("TX.VAL.TECH.MF.ZS", "%"),
}

selected_indicator = st.sidebar.selectbox(
    "Select indicator",
    options=list(INDICATORS.keys())
)

@st.cache_data
def fetch_data(country_codes, indicator_code, start, end):
    country_str = ";".join(country_codes)
    url = f"http://api.worldbank.org/v2/country/{country_str}/indicator/{indicator_code}"
    params = {"date": f"{start}:{end}", "format": "json", "per_page": 500}
    response = requests.get(url, params=params)
    if response.status_code != 200:
        return pd.DataFrame()
    raw = response.json()
    if len(raw) < 2 or not raw[1]:
        return pd.DataFrame()
    records = []
    for entry in raw[1]:
        if entry["value"] is not None:
            records.append({
                "country": entry["country"]["value"],
                "year": int(entry["date"]),
                "value": float(entry["value"])
            })
    return pd.DataFrame(records)

if not selected_countries:
    st.warning("Please select at least one country.")
else:
    country_codes = [COUNTRIES[c] for c in selected_countries]
    indicator_code, unit = INDICATORS[selected_indicator]

    with st.spinner("Fetching data from World Bank API..."):
        df = fetch_data(tuple(country_codes), indicator_code, start_year, end_year)

    if df.empty:
        st.error("No data found for the selected parameters.")
    else:
        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader(f"{selected_indicator} ({start_year}–{end_year})")
            fig, ax = plt.subplots(figsize=(10, 5))
            for country in df["country"].unique():
                cdf = df[df["country"] == country].sort_values("year")
                ax.plot(cdf["year"], cdf["value"], marker="o", label=country, linewidth=2)
            ax.set_xlabel("Year", fontsize=11)
            ax.set_ylabel(unit, fontsize=11)
            ax.legend()
            ax.grid(True, alpha=0.3)
            fig.tight_layout()
            st.pyplot(fig)

        with col2:
            st.subheader("Summary Statistics")
            summary = df.groupby("country")["value"].agg(["mean", "min", "max"]).round(2)
            summary.columns = ["Average", "Min", "Max"]
            st.dataframe(summary, use_container_width=True)

        st.subheader("Raw Data")
        pivot = df.pivot_table(index="year", columns="country", values="value").round(2)
        st.dataframe(pivot, use_container_width=True)

st.markdown("---")
st.markdown("Built by **Mohamed Ali Robleh** | Data: World Bank Open Data API | github.com/MohamedAliRobleh")
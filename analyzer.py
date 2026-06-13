import requests
import pandas as pd
import matplotlib.pyplot as plt

class WorldBankAnalyzer:
    """Analyzes economic indicators related to AI adoption from World Bank API."""
    
    BASE_URL = "http://api.worldbank.org/v2"
    
    def __init__(self, countries: list, start_year: int, end_year: int):
        self.countries = countries
        self.start_year = start_year
        self.end_year = end_year
        self.data = {}
    
    def fetch_indicator(self, indicator: str, label: str) -> pd.DataFrame:
        """Fetch a specific indicator from World Bank API."""
        country_str = ";".join(self.countries)
        url = f"{self.BASE_URL}/country/{country_str}/indicator/{indicator}"
        params = {
            "date": f"{self.start_year}:{self.end_year}",
            "format": "json",
            "per_page": 500
        }
        
        print(f"Fetching {label}...")
        response = requests.get(url, params=params)
        
        if response.status_code != 200:
            print(f"Error fetching data: {response.status_code}")
            return pd.DataFrame()
        
        raw = response.json()
        if len(raw) < 2 or not raw[1]:
            print(f"No data found for {label}")
            return pd.DataFrame()
        
        records = []
        for entry in raw[1]:
            if entry["value"] is not None:
                records.append({
                    "country": entry["country"]["value"],
                    "year": int(entry["date"]),
                    "value": float(entry["value"])
                })
        
        df = pd.DataFrame(records)
        self.data[label] = df
        return df
    
    def analyze(self, df: pd.DataFrame, label: str):
        """Print basic statistics for an indicator."""
        if df.empty:
            return
        
        print(f"\n--- {label} ---")
        summary = df.groupby("country")["value"].agg(["mean", "min", "max"])
        summary.columns = ["Average", "Min", "Max"]
        print(summary.round(2))
    
    def plot(self, df: pd.DataFrame, label: str, unit: str):
        """Plot indicator trends by country."""
        if df.empty:
            return
        
        plt.figure(figsize=(12, 6))
        
        for country in df["country"].unique():
            country_data = df[df["country"] == country].sort_values("year")
            plt.plot(
                country_data["year"],
                country_data["value"],
                marker="o",
                label=country
            )
        
        plt.title(f"{label} ({self.start_year}-{self.end_year})", fontsize=14)
        plt.xlabel("Year")
        plt.ylabel(unit)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        filename = f"{label.lower().replace(' ', '_')}.png"
        plt.savefig(filename)
        print(f"Chart saved: {filename}")
        plt.show()


def main():
    # Countries to analyze (Canada + emerging economies)
    countries = ["CA", "DJ", "KE", "SN", "ET"]
    
    analyzer = WorldBankAnalyzer(
        countries=countries,
        start_year=2010,
        end_year=2023
    )
    
    # Indicator 1: Internet users (% of population)
    internet_df = analyzer.fetch_indicator("IT.NET.USER.ZS", "Internet Users %")
    analyzer.analyze(internet_df, "Internet Users %")
    analyzer.plot(internet_df, "Internet Users", "% of Population")
    
    # Indicator 2: GDP per capita (USD)
    gdp_df = analyzer.fetch_indicator("NY.GDP.PCAP.CD", "GDP per Capita")
    analyzer.analyze(gdp_df, "GDP per Capita")
    analyzer.plot(gdp_df, "GDP per Capita", "USD")
    
    # Indicator 3: High-tech exports (% of manufactured exports)
    tech_df = analyzer.fetch_indicator("TX.VAL.TECH.MF.ZS", "High-Tech Exports %")
    analyzer.analyze(tech_df, "High-Tech Exports %")
    analyzer.plot(tech_df, "High-Tech Exports", "% of Manufactured Exports")
    
    print("\nAnalysis complete!")


if __name__ == "__main__":
    main()
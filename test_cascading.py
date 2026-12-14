import pandas as pd

# Load daily data
daily = pd.read_csv("data/03_Daily_AQI.csv")
stations = pd.read_csv("data/01_Stations.csv")
dates = pd.read_csv("data/02_Dates.csv")

df = daily.merge(stations, on='StationKey').merge(dates, on='DateKey')
print("Total rows:", len(df))

# Test cascading filter logic
all_states = sorted(df['State'].unique().tolist())
print(f"Total states: {len(all_states)}")

# State = Delhi
sel_states = ['Delhi']
cities_in_delhi = sorted(df[df['State'].isin(sel_states)]['City'].unique().tolist())
print("Cities in Delhi:", cities_in_delhi)

stns_in_delhi = sorted(df[df['State'].isin(sel_states)]['Station Name'].unique().tolist())
print("Stations in Delhi count:", len(stns_in_delhi))

# When State is cleared
sel_states = []
available_cities = sorted(df['City'].unique().tolist()) if not sel_states else cities_in_delhi
print("Available cities when state cleared count:", len(available_cities))

# Test Bottom 10 stations (Cleanest)
stn_summary = df.groupby(['Station Name', 'City', 'State']).agg(
    Average_AQI=('Daily_Avg_AQI', 'mean'),
    Max_AQI=('Daily_Max_AQI', 'max'),
    Total_Days=('Daily_Avg_AQI', 'count'),
    Severe_Days=('AQI_Category', lambda x: (x == 'Severe').sum()),
    High_Risk_Days=('AQI_Category', lambda x: x.isin(['Poor', 'Very Poor', 'Severe']).sum())
).reset_index()

# Filter stations with at least 30 days of data for meaningful rankings
valid_stns = stn_summary[stn_summary['Total_Days'] >= 30]
print("\nTop 5 Most Polluted Stations:")
print(valid_stns.sort_values('Average_AQI', ascending=False)[['Station Name', 'City', 'Average_AQI', 'Severe_Days', 'High_Risk_Days']].head(5))

print("\nBottom 5 Cleanest Stations:")
print(valid_stns.sort_values('Average_AQI', ascending=True)[['Station Name', 'City', 'Average_AQI', 'Severe_Days', 'High_Risk_Days']].head(5))

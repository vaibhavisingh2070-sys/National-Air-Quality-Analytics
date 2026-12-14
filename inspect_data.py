import pandas as pd
import numpy as np

print("="*60)
print("1. LOADING CSV FILES")
print("="*60)
stations = pd.read_csv("data/01_Stations.csv")
dates = pd.read_csv("data/02_Dates.csv")
daily = pd.read_csv("data/03_Daily_AQI.csv")
print(f"Stations shape: {stations.shape}")
print(f"Dates shape: {dates.shape}")
print(f"Daily shape: {daily.shape}")

print("\n" + "="*60)
print("2. COLUMN NAMES & DATA TYPES")
print("="*60)
print("--- STATIONS ---")
print(stations.dtypes)
print(stations.head(2))

print("\n--- DATES ---")
print(dates.dtypes)
print(dates.head(2))

print("\n--- DAILY ---")
print(daily.dtypes)
print(daily.head(2))

print("\n" + "="*60)
print("3. NULL VALUES")
print("="*60)
print("Stations nulls:\n", stations.isnull().sum())
print("\nDates nulls:\n", dates.isnull().sum())
print("\nDaily nulls:\n", daily.isnull().sum())

print("\n" + "="*60)
print("4. CHECK DUPLICATE STATIONKEY-DATEKEY IN DAILY")
print("="*60)
daily_dup = daily.duplicated(subset=['StationKey', 'DateKey']).sum()
print(f"Duplicate (StationKey, DateKey) pairs in Daily: {daily_dup}")

print("\n" + "="*60)
print("6. CHECK DATEKEY MAPPING")
print("="*60)
print("DateKey range in Dates:", dates['DateKey'].min(), "to", dates['DateKey'].max())
print("Date range in Dates:", dates['Date'].min(), "to", dates['Date'].max())
print("DateKey range in Daily:", daily['DateKey'].min(), "to", daily['DateKey'].max())
missing_datekeys = set(daily['DateKey']) - set(dates['DateKey'])
print("Daily DateKeys not in Dates:", len(missing_datekeys))

print("\n" + "="*60)
print("7. CHECK STATIONKEY MAPPING")
print("="*60)
print("StationKey range in Stations:", stations['StationKey'].min(), "to", stations['StationKey'].max())
print("StationKey count:", len(stations['StationKey'].unique()))
print("StationKey in Daily not in Stations:", len(set(daily['StationKey']) - set(stations['StationKey'])))
# Check if any StationKey maps to multiple State/City/Station Name in stations table
stn_map_check = stations.groupby('StationKey').agg({'State': 'nunique', 'City': 'nunique', 'Station Name': 'nunique'})
inconsistent_stns = stn_map_check[(stn_map_check > 1).any(axis=1)]
print(f"StationKeys with inconsistent State/City/Name: {len(inconsistent_stns)}")

print("\n" + "="*60)
print("8. AQI VALUE CHECKS IN DAILY")
print("="*60)
print("Daily_Avg_AQI stats:")
print(daily[['Daily_Avg_AQI', 'Daily_Max_AQI', 'Daily_Min_AQI', 'Valid_Hours', 'Missing_Hours']].describe())
print("AQI Categories counts:\n", daily['AQI_Category'].value_counts(dropna=False))
print("Negative AQI count:", (daily['Daily_Avg_AQI'] < 0).sum())
print("AQI > 500 count:", (daily['Daily_Avg_AQI'] > 500).sum())
print("Max AQI recorded:", daily['Daily_Max_AQI'].max())

print("\n" + "="*60)
print("INSPECTING HOURLY DATA (SAMPLE/CHUNK)")
print("="*60)
# Check hourly without reading all 200MB into memory all at once or let's inspect its structure
hourly_sample = pd.read_csv("data/04_Hourly_AQI.csv", nrows=1000)
print("Hourly columns:", hourly_sample.columns.tolist())
print("Hourly dtypes:\n", hourly_sample.dtypes)
print(hourly_sample.head(3))

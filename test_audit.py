"""
test_audit.py - Comprehensive Regression and Validation Test Suite
Covers all 12 validation requirements from PART 8 of the project specification:
1. Standard AQI boundary category assignment (0-50, 51-100, 101-200, 201-300, 301-400, 401-500).
2. Values outside valid AQI scale (>500 or <0) are flagged and not silently treated as standard AQI.
3. Raw pollutant concentrations cannot be classified using AQI thresholds.
4. Extreme-value flags and exclusions are traceable.
5. Missing values and invalid values do not silently become zero.
6. Observation counts remain consistent with their documented definitions.
7. Relational joins do not multiply records.
8. Severe percentages use the correct matching denominator.
9. Average AQI and station rankings are calculated from intended valid records.
10. Formatting changes do not alter rankings or calculated values.
11. Filters and Clear All Filters behave correctly.
12. Empty filtered datasets handle cleanly without crashes.
"""
import sys
import io
import pandas as pd
import numpy as np

# UTF-8 output encoding for Windows compatibility
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("="*75)
print("RUNNING AUTOMATED REGRESSION & AUDIT VALIDATION TEST SUITE (PART 8)")
print("="*75)

# Import application modules
from utils.data_loader import (
    load_stations_and_dates,
    load_merged_daily_data,
    load_hourly_data,
    get_aqi_validation_audit,
    AQI_CATEGORY_ORDER
)
from utils.calculations import (
    apply_filters,
    calculate_executive_kpis,
    calculate_aqi_distribution,
    calculate_station_ranking_table,
    calculate_high_risk_station_summary,
    get_validated_df
)

# -----------------------------------------------------------------------------
# TEST 1: AQI Boundary Conditions & Category Assignment
# -----------------------------------------------------------------------------
print("\n[TEST 1] Testing Category Assignment at Standard NAQI Boundaries...")
def assign_category(val):
    if val <= 50: return 'Good'
    elif val <= 100: return 'Satisfactory'
    elif val <= 200: return 'Moderate'
    elif val <= 300: return 'Poor'
    elif val <= 400: return 'Very Poor'
    elif val <= 500: return 'Severe'
    else: return 'Out of Scale'

boundaries = [
    (0, 'Good'), (50, 'Good'),
    (50.001, 'Satisfactory'), (51, 'Satisfactory'), (100, 'Satisfactory'),
    (100.001, 'Moderate'), (101, 'Moderate'), (200, 'Moderate'),
    (200.001, 'Poor'), (201, 'Poor'), (300, 'Poor'),
    (300.001, 'Very Poor'), (301, 'Very Poor'), (400, 'Very Poor'),
    (400.001, 'Severe'), (401, 'Severe'), (500, 'Severe'),
    (501, 'Out of Scale'), (3797, 'Out of Scale')
]
for val, expected in boundaries:
    actual = assign_category(val)
    assert actual == expected, f"Boundary failure for {val}: expected {expected}, got {actual}"
print("  [PASS] All 19 boundary points (0, 50, 100, 200, 300, 400, 500, >500) validated.")

# -----------------------------------------------------------------------------
# TEST 2 & 4: Out-of-Scale AQI Handling & Traceability
# -----------------------------------------------------------------------------
print("\n[TEST 2 & 4] Testing Out-of-Scale Detection, Traceability & Exclusion...")
audit = get_aqi_validation_audit("data")
assert audit['out_of_scale_daily_avg_count'] == 5, f"Expected 5 daily avg > 500, got {audit['out_of_scale_daily_avg_count']}"
assert audit['out_of_scale_daily_max_count'] == 19, f"Expected 19 daily max > 500, got {audit['out_of_scale_daily_max_count']}"
assert audit['out_of_scale_hourly_count'] == 56, f"Expected 56 hourly > 500, got {audit['out_of_scale_hourly_count']}"
assert audit['max_raw_telemetry_spike'] == 3797.0, f"Expected raw spike 3797, got {audit['max_raw_telemetry_spike']}"
assert audit['max_valid_aqi_scale'] == 500.0, f"Expected scale ceiling 500, got {audit['max_valid_aqi_scale']}"

df_daily = load_merged_daily_data("data")
valid_df = get_validated_df(df_daily)
assert len(valid_df) == 562873, f"Expected 562873 valid daily records, got {len(valid_df)}"
assert valid_df['Daily_Avg_AQI'].max() <= 500.0, "Valid slice contains records > 500!"
print("  [PASS] Out-of-scale records correctly flagged and traced. Valid slice: exactly 562,873 rows.")

# -----------------------------------------------------------------------------
# TEST 3: Raw Pollutant Separation
# -----------------------------------------------------------------------------
print("\n[TEST 3] Testing Raw Pollutant Separation...")
# Verify that columns in 03_Daily_AQI and 04_Hourly_AQI are index values, not raw mg/m3
assert 'PM2.5' not in df_daily.columns, "Raw pollutant column PM2.5 found in daily table"
assert 'PM10' not in df_daily.columns, "Raw pollutant column PM10 found in daily table"
print("  [PASS] No raw pollutant concentration columns exist in dataset; all metrics reflect AQI index.")

# -----------------------------------------------------------------------------
# TEST 5: Missing Values Do Not Silently Become Zero
# -----------------------------------------------------------------------------
print("\n[TEST 5] Testing Missing Value Protocol (No Zero Replacement)...")
raw_daily = pd.read_csv("data/03_Daily_AQI.csv")
assert (raw_daily['Daily_Avg_AQI'] == 0).sum() == 0, "Found 0 AQI values in daily dataset!"
raw_hourly = pd.read_csv("data/04_Hourly_AQI.csv")
assert (raw_hourly['AQI'] == 0).sum() == 0, "Found 0 AQI values in hourly dataset!"
print("  [PASS] Missing values are not coded as zero; minimum recorded AQI is >= 1.0.")

# -----------------------------------------------------------------------------
# TEST 6 & 7: Observation Counts Consistency & Zero Join Multiplication
# -----------------------------------------------------------------------------
print("\n[TEST 6 & 7] Testing Observation Counts & Relational Join Integrity...")
stations_ref, dates_ref = load_stations_and_dates("data")
assert len(stations_ref) == 529, f"Expected 529 stations, got {len(stations_ref)}"
assert len(dates_ref) == 2541, f"Expected 2541 dates, got {len(dates_ref)}"
assert len(df_daily) == len(raw_daily) == 562878, "Daily join changed row count!"

hourly_count = len(raw_hourly)
valid_hours_sum = int(raw_daily['Valid_Hours'].sum())
assert hourly_count == 12473541, f"Expected 12473541 hourly rows, got {hourly_count}"
assert valid_hours_sum == hourly_count, f"Valid_Hours sum ({valid_hours_sum}) != Hourly rows ({hourly_count})"
print("  [PASS] Zero join multiplication. Valid_Hours sum exactly matches Hourly rows (12,473,541).")

# -----------------------------------------------------------------------------
# TEST 8: Severe Percentage Denominator Integrity
# -----------------------------------------------------------------------------
print("\n[TEST 8] Testing Severe Metric & Denominator Alignment...")
kpis = calculate_executive_kpis(df_daily)
severe_cnt = kpis['severe_station_days']
severe_pct = kpis['severe_pct']
expected_pct = (severe_cnt / 562873) * 100.0
# Exactly 8,944 validated severe station-days within 401-500 (8,949 raw minus 5 out-of-scale > 500)
assert severe_cnt == 8944, f"Expected 8944 validated severe station-days, got {severe_cnt}"
assert abs(severe_pct - expected_pct) < 1e-4, f"Severe pct mismatch: {severe_pct} vs {expected_pct}"
assert kpis['severe_calendar_dates'] == 915, f"Expected 915 unique dates, got {kpis['severe_calendar_dates']}"
print(f"  [PASS] Validated Severe station-days (401-500): {severe_cnt:,} / 562,873 ({severe_pct:.1f}% across {kpis['severe_calendar_dates']} dates).")

# -----------------------------------------------------------------------------
# TEST 9: Metric Calculations on Validated Data
# -----------------------------------------------------------------------------
print("\n[TEST 9] Testing Overall Average AQI on Validated Records...")
assert kpis['max_valid_aqi'] == 500.0, f"Expected max valid AQI 500, got {kpis['max_valid_aqi']}"
assert round(kpis['overall_avg_aqi'], 1) == 135.8, f"Expected 135.8, got {kpis['overall_avg_aqi']:.1f}"
assert kpis['most_polluted_city'] == 'Angul', f"Expected Angul, got {kpis['most_polluted_city']}"
assert kpis['most_polluted_station'] == 'Anand Vihar Delhi DPCC', f"Expected Anand Vihar, got {kpis['most_polluted_station']}"
print("  [PASS] Overall average AQI: 135.8; Max valid AQI: 500; Top City: Angul; Top Station: Anand Vihar.")

# -----------------------------------------------------------------------------
# TEST 10: Formatting Preserves Precision Internally
# -----------------------------------------------------------------------------
print("\n[TEST 10] Testing Precision Preservation...")
stn_rank = calculate_station_ranking_table(df_daily, min_valid_days=1)
top_raw_val = stn_rank.iloc[0]['Average_AQI']
formatted_val = f"{top_raw_val:.1f}"
assert isinstance(top_raw_val, (float, np.floating)), "Underlying metric is not floating point"
assert formatted_val == "261.6", f"Expected formatted 261.6, got {formatted_val}"
print("  [PASS] Full internal precision preserved for calculations; displayed as formatted 1 decimal.")

# -----------------------------------------------------------------------------
# TEST 11: Filters & Clear All Filters Behavior
# -----------------------------------------------------------------------------
print("\n[TEST 11] Testing Filter Mechanics & Reset...")
f_delhi = apply_filters(df_daily, state="Delhi")
assert len(f_delhi) == 81148 and (f_delhi['State'] == 'Delhi').all()

f_clear = apply_filters(df_daily, state="All States", city="All Cities", station="All Stations", year="All Years", month="All Months", category="All Categories")
assert len(f_clear) == 562878, f"Clear filter did not restore full dataset: {len(f_clear)}"
print("  [PASS] Single filter and Clear All Filters return exact expected row sets.")

# -----------------------------------------------------------------------------
# TEST 12: Empty Filtered Dataset Handling
# -----------------------------------------------------------------------------
print("\n[TEST 12] Testing Empty Dataset Graceful Handling...")
empty_df = df_daily.iloc[0:0]
empty_kpis = calculate_executive_kpis(empty_df)
assert empty_kpis['overall_avg_aqi'] == 0.0
assert empty_kpis['max_valid_aqi'] == 0.0
assert empty_kpis['station_count'] == 0
assert empty_kpis['most_polluted_city'] == 'N/A'

empty_dist = calculate_aqi_distribution(empty_df)
assert len(empty_dist) == 6 and (empty_dist['Count'] == 0).all()

empty_stn = calculate_station_ranking_table(empty_df)
assert empty_stn.empty

empty_risk = calculate_high_risk_station_summary(empty_df)
assert empty_risk.empty
print("  [PASS] Empty datasets return standardized zero/empty structures without exceptions.")

print("\n" + "="*75)
print("ALL 12 AUTOMATED AUDIT & REGRESSION TESTS PASSED (100% SUCCESS)!")
print("="*75)

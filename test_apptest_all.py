"""
test_apptest_all.py - Complete interactive simulation test using Streamlit's official AppTest framework
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from streamlit.testing.v1 import AppTest

print("="*70)
print("TESTING FULL STREAMLIT APP WORKFLOW USING AppTest")
print("="*70)

at = AppTest.from_file("app.py", default_timeout=60)
at.run()
assert not at.exception, f"Initial run exception: {at.exception}"
print("[OK] App started cleanly with 0 exceptions.")

# 1. Verify Page 1 default elements
assert "Page 1 — Executive Overview" in at.markdown[2].value
print("[OK] Page 1 (Executive Overview) loaded by default.")
print(f"  Sidebar Navigation selection: {at.sidebar.radio[0].value}")
p1_charts = at.get("plotly_chart")
assert len(p1_charts) == 3, f"Expected 3 charts on Page 1, found {len(p1_charts)}"
print(f"  Page 1 Plotly charts rendered: {len(p1_charts)}")
for c in p1_charts:
    print(f"    - Chart ID: {c.proto.id}")

# 2. Navigate to Page 2 (Geographic Pollution Analysis)
print("\nTesting Navigation -> Page 2 (Geographic Pollution Analysis)...")
at.sidebar.radio[0].set_value("2. Geographic Pollution Analysis").run()
assert not at.exception, f"Page 2 exception: {at.exception}"
assert "Page 2 — Geographic Pollution Analysis" in at.markdown[2].value
p2_charts = at.get("plotly_chart")
assert len(p2_charts) == 4, f"Expected 4 charts on Page 2, found {len(p2_charts)}"
assert len(at.dataframe) >= 1, "Expected High-Pollution Station table on Page 2"
print(f"[OK] Page 2 loaded successfully with {len(p2_charts)} Plotly charts and High-Pollution Station table.")
for c in p2_charts:
    print(f"    - Chart ID: {c.proto.id}")

# 3. Navigate to Page 3 (Temporal AQI Analysis)
print("\nTesting Navigation -> Page 3 (Temporal AQI Analysis)...")
at.sidebar.radio[0].set_value("3. Temporal AQI Analysis").run()
assert not at.exception, f"Page 3 exception: {at.exception}"
assert "Page 3 — Temporal AQI Analysis" in at.markdown[2].value
p3_charts = at.get("plotly_chart")
assert len(p3_charts) == 3, f"Expected 3 charts on Page 3, found {len(p3_charts)}"
assert len(at.dataframe) >= 1, "Expected Worst Dates table on Page 3"
print(f"[OK] Page 3 loaded successfully with {len(p3_charts)} Plotly charts and Worst Dates table.")
for c in p3_charts:
    print(f"    - Chart ID: {c.proto.id}")

# 4. Navigate to Page 4 (Hourly Pollution Analysis)
print("\nTesting Navigation -> Page 4 (Hourly Pollution Analysis)...")
at.sidebar.radio[0].set_value("4. Hourly Pollution Analysis").run()
assert not at.exception, f"Page 4 exception: {at.exception}"
assert "Page 4 — Hourly Pollution Analysis" in at.markdown[2].value
p4_charts = at.get("plotly_chart")
assert len(p4_charts) >= 2, f"Expected at least 2 charts on Page 4, found {len(p4_charts)}"
print(f"[OK] Page 4 loaded successfully with {len(p4_charts)} Plotly charts.")
for c in p4_charts:
    print(f"    - Chart ID: {c.proto.id}")

# 5. Test Filters: Select State = "Delhi"
print("\nTesting Filters: Selecting State = 'Delhi'...")
at.sidebar.selectbox(key="filter_state").set_value("Delhi").run()
assert not at.exception, f"State filter exception: {at.exception}"
print(f"  Active State: {at.sidebar.selectbox(key='filter_state').value}")
city_options = at.sidebar.selectbox(key="filter_city").options
print(f"  Available cities in Delhi: {city_options}")
assert "Delhi" in city_options

# 6. Test Cascading: Select City = "Delhi"
print("\nTesting Cascading: Selecting City = 'Delhi'...")
at.sidebar.selectbox(key="filter_city").set_value("Delhi").run()
assert not at.exception, f"City filter exception: {at.exception}"
stn_options = at.sidebar.selectbox(key="filter_station").options
print(f"  Stations in Delhi count: {len(stn_options) - 1}")
assert len(stn_options) > 1

# 7. Test Cascading: Select Station
sel_station = stn_options[1]
print(f"\nTesting Station Selection: '{sel_station}'...")
at.sidebar.selectbox(key="filter_station").set_value(sel_station).run()
assert not at.exception, f"Station filter exception: {at.exception}"

# 8. Test Year & Month Filters
print("\nTesting Year & Month Selection: Year='2020', Month='11 - November'...")
at.sidebar.selectbox(key="filter_year").set_value("2020")
at.sidebar.selectbox(key="filter_month").set_value("11 - November").run()
assert not at.exception, f"Date filter exception: {at.exception}"

# 9. Return to Page 1 with all filters active
print("\nReturning to Page 1 with multi-filters active...")
at.sidebar.radio[0].set_value("1. Executive Overview").run()
assert not at.exception, f"Page 1 with filters exception: {at.exception}"
print("[OK] Page 1 rendered cleanly with filtered dataset.")

# 10. Click 'Clear All Filters'
print("\nTesting 'Clear All Filters' button...")
at.sidebar.button(key="btn_clear_filters").click().run()
assert not at.exception, f"Clear filters exception: {at.exception}"
assert at.sidebar.selectbox(key="filter_state").value == "All States"
assert at.sidebar.selectbox(key="filter_city").value == "All Cities"
assert at.sidebar.selectbox(key="filter_station").value == "All Stations"
assert at.sidebar.selectbox(key="filter_year").value == "All Years"
assert at.sidebar.selectbox(key="filter_month").value == "All Months"
assert at.sidebar.selectbox(key="filter_category").value == "All Categories"
print("[OK] All 6 filters reset to 'All ...' successfully.")

print("\n" + "="*70)
print("ALL STREAMLIT INTERACTION TESTS PASSED (100% GREEN)")
print("="*70)

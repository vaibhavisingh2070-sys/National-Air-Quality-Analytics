"""
================================================================================
CPCB AIR QUALITY ANALYTICS DASHBOARD (Student Edition)
Problem Statement:
"Analyze air quality across monitoring stations to identify pollution hotspots,
temporal pollution patterns, AQI severity trends, and consistently high-risk locations,
enabling data-driven prioritization of areas requiring air-quality intervention."
================================================================================
"""
import streamlit as st
import pandas as pd
import numpy as np

# Page configuration
st.set_page_config(
    page_title="AQI Analytics Dashboard",
    page_icon="🌫️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Clean, Modern Dark-Slate Theme Styling
CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    .main {
        background-color: #0b0f19;
    }
    
    /* Header banner */
    .dashboard-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        padding: 18px 22px;
        border-radius: 10px;
        border: 1px solid #334155;
        margin-bottom: 20px;
    }
    .dashboard-title {
        color: #38bdf8;
        font-size: 20px;
        font-weight: 700;
        margin: 0;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .dashboard-subtitle {
        color: #94a3b8;
        font-size: 13px;
        margin-top: 5px;
        line-height: 1.5;
    }
    
    /* 6 KPI Cards Grid */
    .kpi-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
        gap: 12px;
        margin-bottom: 20px;
    }
    .kpi-card {
        background: #1e293b;
        padding: 14px 16px;
        border-radius: 8px;
        border: 1px solid #334155;
    }
    .kpi-title {
        color: #94a3b8;
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 4px;
    }
    .kpi-value {
        color: #f8fafc;
        font-size: 20px;
        font-weight: 700;
    }
    .kpi-subtext {
        font-size: 11px;
        margin-top: 4px;
    }
    .kpi-blue { color: #38bdf8; }
    .kpi-green { color: #4ade80; }
    .kpi-amber { color: #fbbf24; }
    .kpi-red { color: #f87171; }
    
    /* Insight Callouts */
    .finding-card {
        background: #132337;
        border-left: 4px solid #38bdf8;
        padding: 10px 14px;
        border-radius: 0 6px 6px 0;
        margin-bottom: 8px;
        font-size: 13px;
        color: #e2e8f0;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Imports from modular utilities
from utils.data_loader import (
    load_merged_daily_data, 
    load_stations_and_dates,
    load_hourly_station_aggregates,
    get_filtered_hourly_aggregates,
    get_aqi_validation_audit
)
from utils.calculations import (
    apply_filters,
    calculate_executive_kpis,
    calculate_aqi_distribution,
    calculate_aqi_timeline,
    calculate_state_comparison,
    calculate_city_comparison,
    calculate_station_ranking_table,
    calculate_high_risk_station_summary,
    calculate_temporal_patterns,
    generate_automated_insights
)
from utils.visualizations import (
    plot_aqi_distribution,
    plot_aqi_timeline,
    plot_top_stations,
    plot_bottom_stations,
    plot_state_comparison,
    plot_city_comparison,
    plot_monthly_seasonality,
    plot_yearly_comparison,
    plot_category_distribution_by_year,
    plot_diurnal_cycle,
    plot_hourly_heatmap,
    plot_single_station_hourly
)

# -----------------------------------------------------------------------------
# Data Ingestion
# -----------------------------------------------------------------------------
try:
    df_daily = load_merged_daily_data("data")
    stations_ref, dates_ref = load_stations_and_dates("data")
except Exception as e:
    st.error(f"Failed to load dataset: {str(e)}")
    st.stop()

# -----------------------------------------------------------------------------
# Sidebar: Navigation & Interactive Filters
# -----------------------------------------------------------------------------
st.sidebar.markdown("### 🌫️ AQI Analytics Dashboard")
st.sidebar.caption("Central Pollution Control Board (CPCB)\nRelational Dataset")
st.sidebar.markdown("---")

st.sidebar.markdown("#### Navigation")
nav_selection = st.sidebar.radio(
    "Go to:",
    [
        "1. Executive Overview",
        "2. Geographic Pollution Analysis",
        "3. Temporal AQI Analysis",
        "4. Hourly Pollution Analysis"
    ],
    key="nav_page"
)

st.sidebar.markdown("---")
st.sidebar.markdown("#### Interactive Filters")

# Initialize session state filter keys
filter_defaults = {
    "filter_state": "All States",
    "filter_city": "All Cities",
    "filter_station": "All Stations",
    "filter_year": "All Years",
    "filter_month": "All Months",
    "filter_category": "All Categories"
}
for k, v in filter_defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Cascading callback functions
def on_state_change():
    """When state changes, reset city and station if no longer in state."""
    selected_st = st.session_state.filter_state
    if selected_st == "All States":
        st.session_state.filter_city = "All Cities"
        st.session_state.filter_station = "All Stations"
    else:
        cities_in_state = stations_ref[stations_ref['State'] == selected_st]['City'].unique()
        if st.session_state.filter_city not in cities_in_state:
            st.session_state.filter_city = "All Cities"
            st.session_state.filter_station = "All Stations"

def on_city_change():
    """When city changes, reset station if no longer in city."""
    selected_ct = st.session_state.filter_city
    if selected_ct == "All Cities":
        st.session_state.filter_station = "All Stations"
    else:
        stns_in_city = stations_ref[stations_ref['City'] == selected_ct]['Station Name'].unique()
        if st.session_state.filter_station not in stns_in_city:
            st.session_state.filter_station = "All Stations"

def clear_all_filters():
    """Completely resets all filter session states to their default 'All' values."""
    st.session_state.filter_state = "All States"
    st.session_state.filter_city = "All Cities"
    st.session_state.filter_station = "All Stations"
    st.session_state.filter_year = "All Years"
    st.session_state.filter_month = "All Months"
    st.session_state.filter_category = "All Categories"

# 1. State Filter Options
all_states = sorted(stations_ref['State'].dropna().unique().tolist())
state_options = ["All States"] + all_states
if st.session_state.filter_state not in state_options:
    st.session_state.filter_state = "All States"

selected_state = st.sidebar.selectbox(
    "State / UT",
    options=state_options,
    key="filter_state",
    on_change=on_state_change
)

# 2. Cascading City Filter Options
if selected_state == "All States":
    available_cities = sorted(stations_ref['City'].dropna().unique().tolist())
else:
    available_cities = sorted(stations_ref[stations_ref['State'] == selected_state]['City'].dropna().unique().tolist())

city_options = ["All Cities"] + available_cities
if st.session_state.filter_city not in city_options:
    st.session_state.filter_city = "All Cities"

selected_city = st.sidebar.selectbox(
    "City",
    options=city_options,
    key="filter_city",
    on_change=on_city_change
)

# 3. Cascading Monitoring Station Filter Options
if selected_city != "All Cities":
    available_stations = sorted(stations_ref[stations_ref['City'] == selected_city]['Station Name'].dropna().unique().tolist())
elif selected_state != "All States":
    available_stations = sorted(stations_ref[stations_ref['State'] == selected_state]['Station Name'].dropna().unique().tolist())
else:
    available_stations = sorted(stations_ref['Station Name'].dropna().unique().tolist())

station_options = ["All Stations"] + available_stations
if st.session_state.filter_station not in station_options:
    st.session_state.filter_station = "All Stations"

selected_station = st.sidebar.selectbox(
    "Monitoring Station",
    options=station_options,
    key="filter_station"
)

# 4. Year Filter Options
available_years = [str(y) for y in sorted(dates_ref['Year'].dropna().unique().tolist())]
year_options = ["All Years"] + available_years
if st.session_state.filter_year not in year_options:
    st.session_state.filter_year = "All Years"

selected_year = st.sidebar.selectbox(
    "Year",
    options=year_options,
    key="filter_year"
)

# 5. Month Filter Options
month_options = ["All Months"] + [
    "01 - January", "02 - February", "03 - March", "04 - April",
    "05 - May", "06 - June", "07 - July", "08 - August",
    "09 - September", "10 - October", "11 - November", "12 - December"
]
if st.session_state.filter_month not in month_options:
    st.session_state.filter_month = "All Months"

selected_month = st.sidebar.selectbox(
    "Month",
    options=month_options,
    key="filter_month"
)

# 6. AQI Category Filter Options
category_options = ["All Categories", "Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
if st.session_state.filter_category not in category_options:
    st.session_state.filter_category = "All Categories"

selected_category = st.sidebar.selectbox(
    "AQI Category",
    options=category_options,
    key="filter_category"
)

# Clear All Filters Button
st.sidebar.button("🔄 Clear All Filters", on_click=clear_all_filters, use_container_width=True, key="btn_clear_filters")

# Apply Central Filtering to Daily Dataset
filtered_df = apply_filters(
    df=df_daily,
    state=selected_state,
    city=selected_city,
    station=selected_station,
    year=selected_year,
    month=selected_month,
    category=selected_category
)

# Filter Status Indicator (Explicit naming)
st.sidebar.markdown("---")
st.sidebar.caption(f"**Daily Station Records:** {len(filtered_df):,} / {len(df_daily):,} ({len(filtered_df)/len(df_daily):.1%})")

# -----------------------------------------------------------------------------
# Top Header Banner
# -----------------------------------------------------------------------------
st.markdown("""
<div class="dashboard-header">
    <div class="dashboard-title">
        <span>🌫️</span> National Air Quality Analytics Dashboard
    </div>
    <div class="dashboard-subtitle">
        <b>Project Problem Statement:</b> Analyze air quality across monitoring stations to identify pollution hotspots,
        temporal pollution patterns, AQI severity trends, and consistently high-risk locations, enabling data-driven
        prioritization of areas requiring air-quality intervention.
    </div>
</div>
""", unsafe_allow_html=True)

# Guard against empty filter results
if filtered_df.empty:
    st.warning("⚠️ No monitoring records match the current filter selection. Please adjust your filters or click **Clear All Filters** in the sidebar.")
    st.stop()


# =============================================================================
# PAGE 1 — EXECUTIVE OVERVIEW
# =============================================================================
if nav_selection == "1. Executive Overview":
    st.markdown("## Page 1 — Executive Overview")
    st.caption("A simple summary of the overall air-quality situation, category distribution, and temporal trends across India.")
    
    kpis = calculate_executive_kpis(filtered_df)
    
    # EXACTLY SIX KPIS (Corrected and validated)
    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-card">
            <div class="kpi-title">1. Overall Average AQI</div>
            <div class="kpi-value kpi-blue">{kpis['overall_avg_aqi']:.1f}</div>
            <div class="kpi-subtext kpi-blue">Validated NAQI Scale (0–500)</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">2. Maximum Valid AQI</div>
            <div class="kpi-value kpi-red">{kpis['max_valid_aqi']:.0f}</div>
            <div class="kpi-subtext kpi-red">Scale Ceiling (Peak Raw Spike: {kpis['peak_telemetry_raw']:.0f}*)</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">3. Number of Monitoring Stations</div>
            <div class="kpi-value kpi-green">{kpis['station_count']:,}</div>
            <div class="kpi-subtext kpi-green">Reporting Stations</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">4. Severe Station-Days</div>
            <div class="kpi-value kpi-red">{kpis['severe_station_days']:,}</div>
            <div class="kpi-subtext kpi-red">{kpis['severe_pct']:.1f}% of Station-Days ({kpis['severe_calendar_dates']:,} Dates)</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">5. Most Polluted City</div>
            <div class="kpi-value kpi-amber" style="font-size:17px;">{kpis['most_polluted_city']}</div>
            <div class="kpi-subtext kpi-amber">Avg AQI: {kpis['city_avg_aqi']:.1f}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">6. Most Polluted Station</div>
            <div class="kpi-value kpi-red" style="font-size:15px; word-break:break-word;">{kpis['most_polluted_station'][:25]}...</div>
            <div class="kpi-subtext kpi-red">Avg AQI: {kpis['station_avg_aqi']:.1f}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.caption("*Note on Data Validation: The standard Indian CPCB Air Quality Index is defined from 0 to 500 (Severe: 401–500). Raw telemetry spikes exceeding 500 (such as 3,797 at Sector 125 Noida UPPCB on 2017-10-17) are flagged as unverified sensor anomalies and excluded from scale-compliant AQI metrics. Readings of exactly 500 reflect CPCB index ceiling clipping during severe episodes.")

    st.markdown("---")
    
    # A. AQI Category Distribution & B. AQI Trend Over Time
    col_a, col_b = st.columns([1, 2])
    with col_a:
        st.markdown("### A. AQI Category Distribution")
        dist_df = calculate_aqi_distribution(filtered_df)
        st.plotly_chart(
            plot_aqi_distribution(dist_df), 
            use_container_width=True, 
            key="executive_category_chart"
        )
        
    with col_b:
        st.markdown("### B. AQI Trend Over Time")
        freq = st.radio(
            "Select Trend Resolution:", 
            ["Daily", "Monthly", "Yearly"], 
            horizontal=True, 
            key="executive_trend_resolution"
        )
        freq_code = 'D' if freq == "Daily" else ('M' if freq == "Monthly" else 'Y')
        timeline_df = calculate_aqi_timeline(filtered_df, frequency=freq_code)
        st.plotly_chart(
            plot_aqi_timeline(timeline_df, frequency=freq_code), 
            use_container_width=True, 
            key="executive_trend_chart"
        )
        
    st.markdown("---")
    
    # C. Top 10 Most Polluted Stations
    st.markdown("### C. Top 10 Most Polluted Stations")
    stn_rank_df = calculate_station_ranking_table(filtered_df, min_valid_days=1)
    if not stn_rank_df.empty:
        top_10 = stn_rank_df.head(10)
        st.plotly_chart(
            plot_top_stations(top_10, title="Top 10 Most Polluted Stations"), 
            use_container_width=True, 
            key="executive_top_station_chart"
        )
    else:
        st.info("No station observations match current criteria.")
        
    st.markdown("---")
    
    # D. Key Findings (3-5 simple, objective findings without causal claims)
    st.markdown("### D. Key Findings")
    findings = generate_automated_insights(filtered_df, peak_hour_str="22:00 (10 PM)")
    for f in findings:
        st.markdown(f"""
        <div class="finding-card">
            📌 {f}
        </div>
        """, unsafe_allow_html=True)


# =============================================================================
# PAGE 2 — GEOGRAPHIC POLLUTION ANALYSIS
# =============================================================================
elif nav_selection == "2. Geographic Pollution Analysis":
    st.markdown("## Page 2 — Geographic Pollution Analysis")
    st.caption("Answers: 'WHERE is pollution worst?' (State/UT comparisons, city rankings, cleanest vs most polluted stations, and high-pollution monitoring locations).")
    
    # A. State/UT-wise Average AQI & B. City-wise Average AQI (Side-by-side)
    geo_col1, geo_col2 = st.columns(2)
    with geo_col1:
        st.markdown("### A. State/UT-wise Average AQI")
        state_df = calculate_state_comparison(filtered_df)
        if not state_df.empty:
            st.plotly_chart(
                plot_state_comparison(state_df), 
                use_container_width=True, 
                key="geo_state_chart"
            )
        else:
            st.info("No state records available.")
            
    with geo_col2:
        st.markdown("### B. City-wise Average AQI")
        city_df = calculate_city_comparison(filtered_df, top_n=15)
        if not city_df.empty:
            st.plotly_chart(
                plot_city_comparison(city_df), 
                use_container_width=True, 
                key="geo_city_chart"
            )
        else:
            st.info("No city records available.")
            
    st.markdown("---")
    
    # C. Top 10 Most Polluted Stations & D. Bottom 10 Stations (Side-by-side)
    st_col1, st_col2 = st.columns(2)
    with st_col1:
        st.markdown("### C. Top 10 Most Polluted Stations")
        stn_pool = calculate_station_ranking_table(filtered_df, min_valid_days=1)
        if not stn_pool.empty:
            top_10_stns = stn_pool.head(10)
            st.plotly_chart(
                plot_top_stations(top_10_stns, title="Top 10 Most Polluted Stations"), 
                use_container_width=True, 
                key="geo_top_station_chart"
            )
        else:
            st.info("No station records match criteria.")
            
    with st_col2:
        st.markdown("### D. Bottom 10 Stations (Cleanest)")
        if not stn_pool.empty:
            bottom_10_stns = stn_pool.tail(10)
            st.plotly_chart(
                plot_bottom_stations(bottom_10_stns), 
                use_container_width=True, 
                key="geo_bottom_station_chart"
            )
        else:
            st.info("No station records match criteria.")
            
    st.markdown("---")
    
    # E. High-Pollution Station Table
    st.markdown("### E. High-Pollution Station Table")
    st.caption("Monitoring stations ordered by Average AQI, showing maximum values, severe days, and high-risk days (Poor, Very Poor, and Severe).")
    
    min_days = st.slider(
        "Filter stations with at least N observation days:", 
        min_value=1, 
        max_value=365, 
        value=30, 
        key="geo_min_obs_slider"
    )
    risk_summary = calculate_high_risk_station_summary(filtered_df, min_valid_days=min_days)
    
    if not risk_summary.empty:
        table_cols = ['Station Name', 'City', 'State', 'Average_AQI', 'Max_AQI', 'Severe_Days', 'Poor_VeryPoor_Severe_Days', 'Total_Days']
        st.dataframe(
            risk_summary[table_cols].rename(columns={
                'Average_AQI': 'Average AQI',
                'Max_AQI': 'Maximum AQI',
                'Severe_Days': 'Severe Days',
                'Poor_VeryPoor_Severe_Days': 'Poor/Very Poor/Severe Days',
                'Total_Days': 'Total Days'
            }).style.format({
                'Average AQI': '{:.1f}',
                'Maximum AQI': '{:.0f}',
                'Severe Days': '{:,}',
                'Poor/Very Poor/Severe Days': '{:,}',
                'Total Days': '{:,}'
            }),
            use_container_width=True,
            height=360
        )
        csv_bytes = risk_summary[table_cols].to_csv(index=False).encode('utf-8')
        st.download_button(
            "📥 Download High-Pollution Station Table (CSV)", 
            csv_bytes, 
            "high_pollution_stations.csv", 
            "text/csv", 
            key="geo_download_csv"
        )
    else:
        st.info("No stations meet the observation threshold. Try lowering the slider value.")


# =============================================================================
# PAGE 3 — TEMPORAL AQI ANALYSIS
# =============================================================================
elif nav_selection == "3. Temporal AQI Analysis":
    st.markdown("## Page 3 — Temporal AQI Analysis")
    st.caption("Answers: 'WHEN is pollution worst?' (Monthly seasonal patterns, yearly progression, category shifts over time, and acute pollution episodes).")
    
    temporal_data = calculate_temporal_patterns(filtered_df)
    
    if temporal_data:
        # A. Monthly Average AQI & B. Yearly Average AQI (Side-by-side)
        t_col1, t_col2 = st.columns(2)
        with t_col1:
            st.markdown("### A. Monthly Average AQI Trend")
            st.plotly_chart(
                plot_monthly_seasonality(temporal_data['month_seasonality']), 
                use_container_width=True, 
                key="temporal_monthly_chart"
            )
        with t_col2:
            st.markdown("### B. Yearly Average AQI Comparison")
            st.plotly_chart(
                plot_yearly_comparison(temporal_data['yearly_stats']), 
                use_container_width=True, 
                key="temporal_yearly_chart"
            )
            
        st.markdown("---")
        
        # C. AQI Category Distribution by Year
        st.markdown("### C. AQI Category Distribution Over Time")
        st.plotly_chart(
            plot_category_distribution_by_year(temporal_data['category_trend']), 
            use_container_width=True, 
            key="temporal_category_chart"
        )
        
        st.markdown("---")
        
        # D. Top 10 Worst Dates & E. Month with Highest Average AQI
        w_col1, w_col2 = st.columns([3, 2])
        with w_col1:
            st.markdown("### D. Top 10 Worst Dates by Average AQI")
            worst_dates = temporal_data['worst_dates']
            st.dataframe(
                worst_dates.style.format({
                    'Date': lambda x: str(x)[:10],
                    'Average AQI': '{:.1f}',
                    'Maximum AQI': '{:.0f}',
                    'Stations Monitored': '{:,}'
                }),
                use_container_width=True,
                height=320
            )
        with w_col2:
            st.markdown("### E. Month with Highest Average AQI")
            hm = temporal_data['highest_month']
            st.markdown(f"""
            <div class="kpi-card" style="margin-bottom:12px;">
                <div class="kpi-title">Peak Pollution Month</div>
                <div class="kpi-value kpi-red">{hm['highest_name']}</div>
                <div class="kpi-subtext kpi-red">Monthly Average AQI: {hm['highest_avg']:.1f}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-title">Lowest Pollution Month</div>
                <div class="kpi-value kpi-green">{hm['lowest_name']}</div>
                <div class="kpi-subtext kpi-green">Monthly Average AQI: {hm['lowest_avg']:.1f}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("Insufficient observation records to compute temporal patterns.")


# =============================================================================
# PAGE 4 — HOURLY POLLUTION ANALYSIS
# =============================================================================
elif nav_selection == "4. Hourly Pollution Analysis":
    st.markdown("## Page 4 — Hourly Pollution Analysis")
    st.caption("Answers: 'At what time of day is AQI generally highest?' (Uses 04_Hourly_AQI.csv with 12.4M observations connected via StationKey and DateKey).")
    
    # Compute station and date keys matching active filters
    stn_keys = None
    if selected_state != "All States" or selected_city != "All Cities" or selected_station != "All Stations":
        stn_mask = pd.Series(True, index=stations_ref.index)
        if selected_state != "All States":
            stn_mask &= (stations_ref['State'] == selected_state)
        if selected_city != "All Cities":
            stn_mask &= (stations_ref['City'] == selected_city)
        if selected_station != "All Stations":
            stn_mask &= (stations_ref['Station Name'] == selected_station)
        stn_keys = tuple(sorted(stations_ref[stn_mask]['StationKey'].tolist()))

    date_keys = None
    if selected_year != "All Years" or selected_month != "All Months":
        dt_mask = pd.Series(True, index=dates_ref.index)
        if selected_year != "All Years":
            dt_mask &= (dates_ref['Year'] == int(selected_year))
        if selected_month != "All Months":
            m_num = int(selected_month.split(" - ")[0])
            dt_mask &= (dates_ref['Month'] == m_num)
        date_keys = tuple(sorted(dates_ref[dt_mask]['DateKey'].tolist()))

    with st.spinner("Analyzing hourly observations..."):
        try:
            hourly_overall, hour_month, stn_hour = get_filtered_hourly_aggregates(
                station_keys_tuple=stn_keys,
                date_keys_tuple=date_keys,
                data_dir="data"
            )
        except Exception as e:
            st.error(f"Error loading hourly dataset: {str(e)}")
            st.stop()

    if hourly_overall.empty:
        st.warning("⚠️ No hourly records match the selected filters. Please adjust the filters or click 'Clear All Filters'.")
        st.stop()
        
    # B. Peak Pollution Hour & C. Lowest Pollution Hour
    peak_row = hourly_overall.loc[hourly_overall['Avg_AQI'].idxmax()]
    min_row = hourly_overall.loc[hourly_overall['Avg_AQI'].idxmin()]
    diurnal_diff = peak_row['Avg_AQI'] - min_row['Avg_AQI']
    total_obs = int(hourly_overall['Obs_Count'].sum()) if 'Obs_Count' in hourly_overall.columns else 12473485
    
    # 12-Hour format helper
    def fmt_hour(h):
        h_int = int(h)
        if h_int == 0:
            return "12 AM (00:00)"
        elif h_int < 12:
            return f"{h_int} AM ({h_int:02d}:00)"
        elif h_int == 12:
            return "12 PM (12:00)"
        else:
            return f"{h_int - 12} PM ({h_int:02d}:00)"

    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-card">
            <div class="kpi-title">B. Peak Pollution Hour</div>
            <div class="kpi-value kpi-red">{fmt_hour(peak_row['Hour'])}</div>
            <div class="kpi-subtext kpi-red">Average AQI: {peak_row['Avg_AQI']:.1f}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">C. Lowest Pollution Hour</div>
            <div class="kpi-value kpi-green">{fmt_hour(min_row['Hour'])}</div>
            <div class="kpi-subtext kpi-green">Average AQI: {min_row['Avg_AQI']:.1f}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Diurnal Difference (Peak - Low)</div>
            <div class="kpi-value kpi-amber">Δ {diurnal_diff:.1f} AQI</div>
            <div class="kpi-subtext kpi-amber">24-Hour Cycle Amplitude</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Hourly Measurement Records</div>
            <div class="kpi-value kpi-blue">{total_obs:,}</div>
            <div class="kpi-subtext kpi-blue">Filtered 04_Hourly_AQI.csv (0–500 scale)</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # A. Average AQI by Hour & D. Hour × Month AQI Heatmap (Side-by-side)
    h_col1, h_col2 = st.columns(2)
    with h_col1:
        st.markdown("### A. Average AQI by Hour (0 – 23)")
        st.plotly_chart(
            plot_diurnal_cycle(hourly_overall), 
            use_container_width=True, 
            key="hourly_profile_chart"
        )
    with h_col2:
        st.markdown("### D. Hour × Month AQI Heatmap")
        st.plotly_chart(
            plot_hourly_heatmap(hour_month), 
            use_container_width=True, 
            key="hourly_heatmap_chart"
        )
        
    st.markdown("---")
    
    # E. Station Hourly Comparison (Optional and simple, select ONE station)
    st.markdown("### E. Station Hourly Comparison")
    st.caption("Select a monitoring station to view its individual 24-hour diurnal profile curve.")
    
    stn_hour_named = stn_hour.merge(stations_ref[['StationKey', 'Station Name']], on='StationKey', how='inner')
    unique_stns = sorted(stn_hour_named['Station Name'].dropna().unique().tolist())
    
    if unique_stns:
        selected_stn = st.selectbox(
            "Select Monitoring Station:", 
            options=unique_stns,
            key="hourly_station_selector"
        )
        if selected_stn:
            stn_slice = stn_hour_named[stn_hour_named['Station Name'] == selected_stn].sort_values('Hour')
            if not stn_slice.empty:
                st.plotly_chart(
                    plot_single_station_hourly(stn_slice, selected_stn), 
                    use_container_width=True, 
                    key="hourly_station_comparison_chart"
                )
    else:
        st.info("No station hourly data available for the current filter.")

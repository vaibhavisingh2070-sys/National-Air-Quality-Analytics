# 🌫️ National Air Quality Analytics Dashboard

### An Interactive Dashboard for Exploring Air Quality Across India

An interactive data analytics project developed using Python, Streamlit, Pandas, NumPy, and Plotly to analyze air quality across monitoring stations, identify pollution hotspots, explore temporal patterns, and understand AQI severity trends.

---

## 📌 Project Overview

Air pollution is an important environmental concern that affects public health and quality of life. Understanding air quality patterns across different locations and time periods can help identify areas that require greater attention.

The **National Air Quality Analytics Dashboard** is designed to analyze air quality data from monitoring stations using interactive visualizations and data analysis techniques.

The dashboard helps users explore geographical pollution patterns, compare AQI across states and cities, understand yearly and monthly trends, and examine hourly pollution patterns.

## 🎯 Problem Statement

Analyze air quality across monitoring stations to identify:

- Pollution hotspots.
- Temporal pollution patterns.
- AQI severity trends.
- Consistently high-risk locations.

The objective is to enable data-driven prioritization of areas requiring air-quality intervention.

## 🎯 Project Objectives

- Analyze air quality across different monitoring stations.
- Identify locations with relatively higher and lower AQI.
- Compare air quality across states and cities.
- Study monthly and yearly AQI trends.
- Understand hourly pollution patterns.
- Present analytical findings through interactive visualizations.

## 📊 Dashboard Modules

### 1. Executive Overview

Provides a summarized view of air quality through KPI cards, AQI distribution, timeline analysis, and automated insights.

### 2. Geographic Pollution Analysis

Explores geographical differences in air quality through:

- State/UT-wise AQI comparison.
- City-wise AQI comparison.
- Top polluted monitoring stations.
- Cleaner monitoring station comparison.
- High-risk station summaries.

### 3. Temporal AQI Analysis

Analyzes how air quality changes over time through:

- Monthly average AQI trends.
- Yearly average AQI comparison.
- AQI category distribution by year.
- Seasonal pollution patterns.

### 4. Hourly Pollution Analysis

Explores hourly pollution behaviour through:

- 24-hour AQI patterns.
- Hourly AQI heatmap.
- Station-level hourly analysis.

## ⚙️ Technologies Used

| Technology | Application |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive dashboard development |
| Pandas | Data processing and manipulation |
| NumPy | Numerical operations |
| Plotly | Interactive charts and visualizations |

## 🗂️ Project Structure

```text
National-Air-Quality-Analytics/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── 01_Stations.csv
│   ├── 02_Dates.csv
│   ├── 03_Daily_AQI.csv
│   └── 04_Hourly_AQI.csv
│
├── utils/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── calculations.py
│   └── visualizations.py
│
├── inspect_data.py
├── verify_dashboard.py
│
└── tests/
    ├── test_apptest_all.py
    ├── test_audit.py
    └── test_cascading.py
```

## 📁 Dataset Information

The project uses four CSV datasets:

| Dataset | Description |
|---|---|
| `01_Stations.csv` | Monitoring station information |
| `02_Dates.csv` | Date-related information |
| `03_Daily_AQI.csv` | Daily air quality observations |
| `04_Hourly_AQI.csv` | Hourly air quality observations |

### Download Large Datasets

Due to GitHub's browser upload size restrictions, the two larger CSV datasets are hosted externally on Google Drive.

| Dataset | Download Link |
|---|---|
| Daily AQI Dataset | [⬇️ Download 03_Daily_AQI.csv](https://drive.google.com/file/d/1B1lTn4Gkx7d4BzGZ4moDpvO6IGjA4qTO/view?usp=sharing) |
| Hourly AQI Dataset | [⬇️ Download 04_Hourly_AQI.csv](https://drive.google.com/file/d/1PuKIHNJfpEdtJvfVaTLAwgezoBpJk-Yv/view?usp=sharing) |

### Dataset Setup

1. Open the Google Drive links above.
2. Download both CSV files.
3. Open the project's `data` folder.
4. Place both downloaded files inside the `data` folder.
5. Keep the original filenames unchanged.

Required filenames:

- `03_Daily_AQI.csv`
- `04_Hourly_AQI.csv`

**Important:** The dashboard requires the datasets to be present in the correct folder to load the analysis successfully.

## 🔍 Data Processing and Validation

The project includes data loading, data merging, filtering, calculations, and validation operations.

The validation audit helps examine data quality issues such as:

- Missing values.
- Duplicate records.
- Unusual AQI readings.
- Values outside the expected AQI range.

These checks help support more reliable analysis and interpretation.

## 🎛️ Interactive Features

- State/UT filtering.
- City filtering.
- Monitoring station filtering.
- Year and month filtering.
- AQI category filtering.
- Cascading filters for geographical selections.
- Clear All Filters functionality.
- Interactive Plotly visualizations.

## 🚀 Installation and Execution

### Step 1: Download the Project

Open the GitHub repository and click:

**Code → Download ZIP**

Extract the downloaded ZIP file.

### Step 2: Download the Datasets

Download the two large CSV files using the Google Drive links provided above.

Place them inside the project's `data` folder.

### Step 3: Install Required Libraries

Open a terminal in the project folder and run:

```bash
pip install -r requirements.txt
```

### Step 4: Run the Dashboard

Execute:

```bash
streamlit run app.py
```

The dashboard will open in your web browser.

## 📦 Requirements

The project requires the following Python libraries:

```text
streamlit
pandas
numpy
plotly
```

These dependencies are listed in `requirements.txt`.

## 🔮 Future Scope

- Integration of additional air quality datasets.
- Expansion of geographical coverage.
- More advanced statistical analysis.
- Predictive analytics using machine learning.
- Additional interactive dashboard features.

## 👩‍💻 Project Team

**Team Members:**

1. Bhavya Priya
2. Vaibhavi Singh

**Course:** BCA – Data Science & Artificial Intelligence

**Project:** National Air Quality Analytics Dashboard

---

## ⭐ Conclusion

The National Air Quality Analytics Dashboard provides an interactive way to explore air quality data through geographical, temporal, and hourly analysis.

By transforming raw air quality datasets into meaningful visual insights, the project aims to make pollution patterns easier to understand and support data-driven environmental analysis.

---

*Developed as an academic project using Python and Data Analytics.*

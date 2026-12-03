# Justice Gap Analytics: Interactive Dashboard

## Project Title
**Justice Gap Analytics: Identifying Procedural Bottlenecks in India's Criminal Justice System**

## Overview
This interactive Streamlit dashboard integrates three validated module datasets to examine the Indian criminal justice pipeline across **Police Investigation (2023)**, **Court Proceedings (2023)**, and **Prison & Undertrial Capacity (2024)** across all 36 States and Union Territories.

## Repository Folder Structure
```
justice_gap_dashboard/
├── app.py                         # Main Streamlit application entry point & page router
├── requirements.txt               # Dependencies (streamlit, pandas, plotly, scipy, statsmodels)
├── README.md                      # Architecture documentation & setup instructions
├── data/
│   └── master_justice_gap_integrated.csv  # Unified integrated dataset (36 records x 89 columns)
├── utils/
│   ├── __init__.py                # Utilities package initialization
│   ├── data_loader.py             # Data loading, validation, caching, and path fallback logic
│   ├── metrics.py                 # KPI calculators, aggregations, correlations, archetypes
│   └── visualizations.py          # Publication-quality Plotly chart generators
└── pages/
    ├── 1_National_Overview.py     # Page 1: High-level executive KPIs, national pipeline summary
    ├── 2_Police_Investigation.py  # Page 2: Police investigation pendency, chargesheeting & disposals
    ├── 3_Courts_and_Justice.py    # Page 3: Court trial workload, clearance rate, stock-to-flow & convictions
    ├── 4_Undertrials_and_Prisons.py# Page 4: Prison occupancy, overcrowding, undertrial share & confinement
    ├── 5_Integrated_Justice_Gap.py # Page 5: Cross-stage bottlenecks, correlation matrix & state archetypes
    └── 6_Methodology_and_Data.py  # Page 6: Data sources, metric formulas, limitations & dataset downloads
```

## Setup & Installation Instructions

### 1. Prerequisites
Ensure Python 3.9+ is installed on your system.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Execution Command
To run the dashboard locally:
```bash
streamlit run app.py
```

The application will launch in your default web browser at `http://localhost:8501`.

## Core Features & Analytical Capabilities
1. **Interactive Global Filtering:** Multi-select filtering by State/UT and Entity Type (State vs Union Territory) dynamically recalculates all KPIs, rankings, charts, and correlation matrices.
2. **6 Specialized Analytics Pages:**
   - **National Overview:** Executive pipeline KPIs, national workload summary, key bottleneck callouts.
   - **Police Investigation:** PIPR %, Substantive CSR %, outcome distributions (Chargesheeted vs Final Report vs Pending).
   - **Courts & Justice Outcomes:** Clearance Rate %, Stock-to-Flow Backlog Clearance Horizon (Years), Effective Conviction Rate on Merits %, non-merit disposals.
   - **Undertrials & Prisons:** Facility occupancy %, overcrowding headcounts, undertrial population shares, confinement duration distribution (<3m to >5 years).
   - **Integrated Justice Gap:** Cross-stage scatter correlations (OLS trendlines), Spearman rank heatmap, State Bottleneck Archetype classification.
   - **Methodology & Data:** Data dictionary, mathematical formulas, ecological disclaimers, downloadable integrated CSV dataset.

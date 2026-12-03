import os
import pandas as pd
import numpy as np

# Try importing Streamlit safely for caching
try:
    import streamlit as st
    cache_decorator = st.cache_data
except ImportError:
    cache_decorator = lambda f: f

REQUIRED_COLUMNS = [
    'meta_state_ut', 'meta_entity_type',
    'pol_pending_previous_year', 'pol_cases_reported', 'pol_total_workload',
    'pol_pending_end_year', 'pol_disposed_total', 'pol_chargesheets_total',
    'pol_pipr_pct_derived', 'pol_substantive_csr_pct_derived',
    'crt_pending_previous_year', 'crt_cases_sent_for_trial', 'crt_total_cases_for_trial',
    'crt_pending_end_year', 'crt_disposed_total', 'crt_trials_completed_merits',
    'crt_clearance_rate_pct_derived', 'crt_stock_to_flow_years_derived',
    'crt_ecr_merits_pct_derived', 'crt_conviction_rate_official_pct',
    'prs_capacity_total', 'prs_inmates_total', 'prs_occupancy_rate_pct',
    'prs_undertrials_total', 'prs_undertrial_share_pct',
    'prs_undertrial_gt_1year_pct', 'prs_undertrial_gt_5years_pct'
]

POSSIBLE_PATHS = [
    os.path.join(os.path.dirname(__file__), '../data/master_justice_gap_integrated.csv'),
    '/workspace/artifacts/master_justice_gap_integrated.csv',
    '/workspace/out/master_justice_gap_integrated.csv',
    'master_justice_gap_integrated.csv',
    'data/master_justice_gap_integrated.csv'
]

@cache_decorator
def load_integrated_data():
    """
    Loads and validates the master integrated justice gap dataset.
    Includes robust path resolution and fallback error handling.
    """
    filepath = None
    for path in POSSIBLE_PATHS:
        abs_path = os.path.abspath(path)
        if os.path.exists(abs_path):
            filepath = abs_path
            break
            
    if not filepath:
        raise FileNotFoundError(
            "Could not locate 'master_justice_gap_integrated.csv'. "
            "Please ensure the dataset file exists in the data/ folder."
        )
        
    df = pd.read_csv(filepath)
    
    # Verify required columns
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise KeyError(
            f"Dataset is missing required columns: {missing_cols}. "
            "Please check the data pipeline export."
        )
        
    # Standardize data types
    df['meta_state_ut'] = df['meta_state_ut'].astype(str).str.strip()
    df['meta_entity_type'] = df['meta_entity_type'].astype(str).str.strip()
    
    # Fill numeric NAs if any
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    df[numeric_cols] = df[numeric_cols].fillna(0)
    
    return df

def get_metadata():
    """Returns dataset metadata, reporting periods, and documentation notes."""
    return {
        "title": "Justice Gap Analytics: Integrated National Dataset",
        "total_records": 36,
        "states_count": 28,
        "uts_count": 8,
        "police_reporting_period": "Calendar Year 2023 (Jan 1 - Dec 31, 2023)",
        "court_reporting_period": "Calendar Year 2023 (Jan 1 - Dec 31, 2023)",
        "prison_reporting_period": "Point-in-time snapshot as of December 31, 2024",
        "data_sources": [
            "NCRB Crime in India (CII) 2023 - Table 17A.2 (Police Disposal)",
            "NCRB Crime in India (CII) 2023 - Table 18A.2 (Court Disposal)",
            "NCRB Prison Statistics India (PSI) 2024 - Tables 1.2, 2.1, 6.4 (Prison & Undertrials)"
        ],
        "temporal_lag_note": (
            "Police and Court metrics reflect contemporaneous 2023 annual flows/stocks, "
            "while Prison metrics reflect the accumulated detention stock as of Dec 31, 2024. "
            "This 1-year lag mirrors real-world procedural accumulation."
        )
    }

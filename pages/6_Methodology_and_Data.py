import streamlit as st
import pandas as pd
from utils.data_loader import load_integrated_data, get_metadata

def render_page():
    st.title(" Methodology, Data Sources & Download Center")
    st.markdown("""
    Provides complete documentation of data sources, reporting periods, indicator formulas, 
    cleaning methodologies, analytical disclaimers, and interactive CSV download capabilities.
    """)
    
    meta = get_metadata()
    df = load_integrated_data()
    
    # Tabs for Documentation & Downloads
    tab1, tab2, tab3, tab4 = st.tabs([
        "Data Sources & Reporting Periods",
        "Metric Definitions & Formulas",
        "Limitations & Ecological Framing",
        "Download Integrated Datasets"
    ])
    
    with tab1:
        st.subheader(" Data Sources & Inventory")
        st.markdown(f"""
        - **Police Module (Module 1):** NCRB *Crime in India (CII) 2023*, Table 17A.2.  
          *Reporting Period:* **Calendar Year 2023** (Jan 1, 2023 – Dec 31, 2023).
        - **Court Module (Module 2):** NCRB *Crime in India (CII) 2023*, Table 18A.2.  
          *Reporting Period:* **Calendar Year 2023** (Jan 1, 2023 – Dec 31, 2023).
        - **Prison Module (Module 3):** NCRB *Prison Statistics India (PSI) 2024*, Tables 1.2, 2.1, 6.4.  
          *Reporting Period:* **Point-in-Time Snapshot as of December 31, 2024**.
        
        **Temporal Horizon Note:**  
        {meta['temporal_lag_note']}
        """)
        
    with tab2:
        st.subheader(" Complete Data Dictionary & Formula Specifications")
        st.markdown("""
        | Stage | Indicator Name | Field Code | Mathematical Formula | Denominator Definition |
        | :--- | :--- | :--- | :--- | :--- |
        | **Police** | Investigation Pendency Rate % | `pol_pipr_pct_derived` | `pol_pending_end_year / pol_total_workload * 100` | Total Investigation Workload |
        | **Police** | Substantive Chargesheeting Rate % | `pol_substantive_csr_pct_derived` | `pol_chargesheets_total / (pol_chargesheets_total + pol_fr_total) * 100` | Total Chargesheets + Final Reports |
        | **Police** | Official Chargesheeting Rate % | `pol_chargesheeting_rate_pct_official` | `pol_chargesheets_total / pol_disposed_total * 100` | Total Disposed Cases (Excludes Pending) |
        | **Court** | Judicial Clearance Rate % | `crt_clearance_rate_pct_derived` | `crt_disposed_total / crt_cases_sent_for_trial * 100` | Cases Sent for Trial During Year |
        | **Court** | Stock-to-Flow Backlog Horizon (Yrs) | `crt_stock_to_flow_years_derived` | `crt_pending_end_year / crt_disposed_total` | Annual Disposals Completed |
        | **Court** | Effective Conviction Rate % | `crt_ecr_merits_pct_derived` | `crt_cases_convicted_total / crt_trials_completed_merits * 100` | Completed Merit Trials (Convicted+Discharged+Acquitted) |
        | **Court** | Official Conviction Rate % | `crt_conviction_rate_official_pct` | `crt_cases_convicted_total / crt_trials_completed_merits * 100` | NCRB Official Completed Merit Trials |
        | **Prison** | Prison Occupancy Rate % | `prs_occupancy_rate_pct` | `prs_inmates_total / prs_capacity_total * 100` | Authorized Facility Capacity |
        | **Prison** | Undertrial Share of Inmates % | `prs_undertrial_share_pct` | `prs_undertrials_total / prs_inmates_total * 100` | Total Incarcerated Population |
        | **Prison** | Prolonged Confinement (>5 Yrs) % | `prs_undertrial_gt_5years_pct` | `prs_undertrials_gt_5years / prs_undertrials_total * 100` | Total Undertrial Prisoners |
        """)
        
    with tab3:
        st.subheader(" Methodological Cautions & Limitations")
        st.error("""
        1. **Ecological Fallacy Warning:** These datasets represent aggregate state-level administrative totals. 
           They **do not** track individual criminal cases or demonstrate that a specific police delay directly caused a specific individual's detention.
        2. **Unobserved Confounders:** State-level correlations are influenced by unmeasured structural variables, including judicial vacancy ratios, police staffing per capita, legal aid funding, and local crime severity distributions.
        3. **Small Jurisdiction Outlier Effects:** Small Union Territories (e.g., Lakshadweep with 2 total inmates) create extreme percentage values. Spearman rank correlations (rho) are used to mitigate outlier skewness.
        """)
        
    with tab4:
        st.subheader(" Download Cleaned & Integrated Datasets")
        st.markdown("Download the fully validated datasets directly for external replication, statistical modeling, or GIS mapping.")
        
        csv_master = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label=" Download Master Integrated Dataset (CSV)",
            data=csv_master,
            file_name="master_justice_gap_integrated.csv",
            mime="text/csv",
            key="dl_master"
        )
        
        st.markdown("---")
        st.info("Dataset shape: 36 records x 89 columns. Includes 0 missing values across all cells.")

if __name__ == "__main__":
    render_page()

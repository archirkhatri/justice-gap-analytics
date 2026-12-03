import streamlit as st
import pandas as pd
from utils.data_loader import load_integrated_data
from utils.metrics import filter_dataset
from utils.visualizations import plot_bar_ranking, plot_workload_vs_disposal, plot_stacked_outcomes

def render_page():
    st.title(" Module 2: Courts & Judicial Bottlenecks (NCRB 2023)")
    st.markdown("""
    Analyzes criminal court trial workloads, clearance rates, backlog horizons (stock-to-flow), 
    and adjudication outcomes (convictions, discharges, acquittals, and non-merit disposals).
    """)
    
    df_raw = load_integrated_data()
    
    # Sidebar Filters
    st.sidebar.header("Filter Options")
    entity_type = st.sidebar.selectbox("Filter Entity Type", ["All", "State", "Union Territory"], key="crt_entity")
    all_states = sorted(df_raw['meta_state_ut'].unique().tolist())
    selected_states = st.sidebar.multiselect("Select State / UT", all_states, key="crt_states")
    
    df = filter_dataset(df_raw, entity_type, selected_states)
    
    if len(df) == 0:
        st.warning("No data available for selected filters.")
        return

    # Court Summary Metrics Cards
    st.subheader(" Judicial Performance Summary Metrics")
    tot_workload = df['crt_total_cases_for_trial'].sum()
    tot_disposed = df['crt_disposed_total'].sum()
    tot_pending = df['crt_pending_end_year'].sum()
    tot_convicted = df['crt_cases_convicted_total'].sum()
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Trial Workload", f"{tot_workload:,}")
    c2.metric("Annual Court Disposals", f"{tot_disposed:,}")
    c3.metric("Pending Trial Stock", f"{tot_pending:,}")
    c4.metric("Total Convictions", f"{tot_convicted:,}")
    
    st.markdown("---")
    
    # Tabs for Visualizations
    tab1, tab2, tab3, tab4 = st.tabs([
        "Clearance Rate (CR %)",
        "Backlog Horizon (Stock-to-Flow Yrs)",
        "Conviction & Trial Outcomes",
        "State Judicial Ledger"
    ])
    
    with tab1:
        st.subheader(" Judicial Clearance Rate (CR %)")
        st.markdown("**Formula:** `Total Disposals / Cases Sent for Trial * 100`. A clearance rate below 100% indicates an expanding trial backlog.")
        fig_cr = plot_bar_ranking(
            df, x_col='crt_clearance_rate_pct_derived',
            title="State-Wise Judicial Clearance Rate (%)",
            height=700
        )
        st.plotly_chart(fig_cr, use_container_width=True)
        
    with tab2:
        st.subheader(" Backlog Stock-to-Flow Clearance Horizon (Years)")
        st.markdown("**Formula:** `Pending Cases at End of Year / Annual Disposals`. Quantifies how many years it will take to clear existing backlogs at current disposal speeds.")
        fig_stf = plot_bar_ranking(
            df, x_col='crt_stock_to_flow_years_derived',
            title="State-Wise Court Stock-to-Flow Horizon (Years)",
            height=700
        )
        st.plotly_chart(fig_stf, use_container_width=True)
        
    with tab3:
        st.subheader(" Judicial Trial Outcomes Breakdown")
        st.markdown("Categorizes trial disposals into Convictions, Discharges, Acquittals, and Non-Merit Disposals (abated/withdrawn/compounded).")
        outcome_cols = [
            'crt_cases_convicted_total', 'crt_cases_discharged',
            'crt_cases_acquitted', 'crt_disposed_without_trial'
        ]
        outcome_names = ['Convicted', 'Discharged', 'Acquitted', 'Disposed Without Trial (Non-Merit)']
        
        fig_out = plot_stacked_outcomes(
            df, outcome_cols, outcome_names,
            title="Judicial Outcome Share by State (%)",
            height=750
        )
        st.plotly_chart(fig_out, use_container_width=True)
        
    with tab4:
        st.subheader(" Judicial Adjudication Data Ledger")
        show_cols = [
            'meta_state_ut', 'crt_total_cases_for_trial', 'crt_pending_end_year',
            'crt_disposed_total', 'crt_clearance_rate_pct_derived',
            'crt_stock_to_flow_years_derived', 'crt_ecr_merits_pct_derived',
            'crt_conviction_rate_official_pct'
        ]
        st.dataframe(df[show_cols].sort_values(by='crt_stock_to_flow_years_derived', ascending=False), use_container_width=True)

if __name__ == "__main__":
    render_page()

import streamlit as st
import pandas as pd
from utils.data_loader import load_integrated_data
from utils.metrics import filter_dataset
from utils.visualizations import plot_bar_ranking, plot_workload_vs_disposal, plot_stacked_outcomes

def render_page():
    st.title(" Module 1: Police Investigation Bottlenecks (NCRB 2023)")
    st.markdown("""
    Examines police workload, investigation pendency, chargesheeting performance, 
    and final-report disposal pathways across 36 States and UTs.
    """)
    
    df_raw = load_integrated_data()
    
    # Sidebar Filters
    st.sidebar.header("Filter Options")
    entity_type = st.sidebar.selectbox("Filter Entity Type", ["All", "State", "Union Territory"], key="pol_entity")
    all_states = sorted(df_raw['meta_state_ut'].unique().tolist())
    selected_states = st.sidebar.multiselect("Select State / UT", all_states, key="pol_states")
    
    df = filter_dataset(df_raw, entity_type, selected_states)
    
    if len(df) == 0:
        st.warning("No data available for selected filters.")
        return

    # Police Metrics Summary Cards
    st.subheader(" Police Investigation Summary Metrics")
    tot_workload = df['pol_total_workload'].sum()
    tot_pending = df['pol_pending_end_year'].sum()
    tot_cs = df['pol_chargesheets_total'].sum()
    tot_fr = df['pol_fr_total'].sum()
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Investigation Workload", f"{tot_workload:,}")
    c2.metric("Pending End of Year", f"{tot_pending:,}")
    c3.metric("Total Chargesheets Submitted", f"{tot_cs:,}")
    c4.metric("Total Final Reports Filed", f"{tot_fr:,}")
    
    st.markdown("---")
    
    # Tabs for Visualizations
    tab1, tab2, tab3, tab4 = st.tabs([
        "Investigation Pendency (PIPR %)",
        "Chargesheeting Performance (CSR %)",
        "Disposal Outcomes Distribution",
        "State Data Table"
    ])
    
    with tab1:
        st.subheader(" Police Investigation Pendency Rate (PIPR %)")
        st.markdown("**Formula:** `Pending Cases at End of Year / (Total Workload - Non-Investigated/Transferred) * 100`")
        fig_pipr = plot_bar_ranking(
            df, x_col='pol_pipr_pct_derived',
            title="State-Wise Police Investigation Pendency Rate (%)",
            height=700
        )
        st.plotly_chart(fig_pipr, use_container_width=True)
        
    with tab2:
        st.subheader(" Substantive Chargesheeting Rate (CSR %)")
        st.markdown("**Formula:** `Chargesheets Submitted / Total Investigation Workload * 100`")
        fig_csr = plot_bar_ranking(
            df, x_col='pol_substantive_csr_pct_derived',
            title="State-Wise Substantive Chargesheeting Rate (%)",
            height=700
        )
        st.plotly_chart(fig_csr, use_container_width=True)
        
    with tab3:
        st.subheader(" Police Investigation Outcome Pathways Breakdown")
        st.markdown("Distribution of case resolutions: Chargesheeted vs Final Report (Untraced/False/Civil) vs Pending Stock.")
        outcome_cols = ['pol_chargesheets_total', 'pol_fr_total', 'pol_pending_end_year']
        outcome_names = ['Chargesheeted', 'Final Report (Closed)', 'Pending Investigation']
        
        fig_out = plot_stacked_outcomes(
            df, outcome_cols, outcome_names,
            title="Police Case Resolution Breakdown by State (%)",
            height=750
        )
        st.plotly_chart(fig_out, use_container_width=True)
        
    with tab4:
        st.subheader(" Police Investigation Data Ledger")
        show_cols = [
            'meta_state_ut', 'pol_total_workload', 'pol_pending_end_year',
            'pol_chargesheets_total', 'pol_fr_total', 'pol_pipr_pct_derived',
            'pol_substantive_csr_pct_derived', 'pol_chargesheeting_rate_pct_official'
        ]
        st.dataframe(df[show_cols].sort_values(by='pol_pipr_pct_derived', ascending=False), use_container_width=True)

if __name__ == "__main__":
    render_page()

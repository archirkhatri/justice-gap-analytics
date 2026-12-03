import streamlit as st
import pandas as pd
from utils.data_loader import load_integrated_data
from utils.metrics import filter_dataset
from utils.visualizations import plot_bar_ranking, plot_detention_duration_stack, plot_stacked_outcomes

def render_page():
    st.title(" Module 3: Prisons & Undertrial Capacity (PSI 2024)")
    st.markdown("""
    Evaluates facility capacity, institutional overcrowding, undertrial population shares, 
    and prolonged pre-trial confinement durations across Indian correctional facilities.
    """)
    
    df_raw = load_integrated_data()
    
    # Sidebar Filters
    st.sidebar.header("Filter Options")
    entity_type = st.sidebar.selectbox("Filter Entity Type", ["All", "State", "Union Territory"], key="prs_entity")
    all_states = sorted(df_raw['meta_state_ut'].unique().tolist())
    selected_states = st.sidebar.multiselect("Select State / UT", all_states, key="prs_states")
    
    df = filter_dataset(df_raw, entity_type, selected_states)
    
    if len(df) == 0:
        st.warning("No data available for selected filters.")
        return

    # Prison Summary Metrics Cards
    st.subheader(" Correctional Facility Summary Metrics")
    tot_cap = df['prs_capacity_total'].sum()
    tot_inmates = df['prs_inmates_total'].sum()
    tot_ut = df['prs_undertrials_total'].sum()
    tot_gt_5y = df['prs_undertrials_gt_5years'].sum()
    
    nat_occ = (tot_inmates / tot_cap * 100) if tot_cap > 0 else 0
    ut_share = (tot_ut / tot_inmates * 100) if tot_inmates > 0 else 0
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Authorized Capacity", f"{tot_cap:,}")
    c2.metric("Total Inmate Population", f"{tot_inmates:,}", delta=f"{nat_occ:.1f}% Occupancy")
    c3.metric("Undertrial Prisoners", f"{tot_ut:,}", delta=f"{ut_share:.1f}% of Inmates")
    c4.metric("Undertrials > 5 Years", f"{tot_gt_5y:,}")
    
    st.markdown("---")
    
    # Tabs for Visualizations
    tab1, tab2, tab3, tab4 = st.tabs([
        "Prison Occupancy & Overcrowding",
        "Undertrial Population Share",
        "Confinement Durations Breakdown",
        "Correctional Data Ledger"
    ])
    
    with tab1:
        st.subheader(" Prison Occupancy Rate (%)")
        st.markdown("**Formula:** `Total Inmates / Authorized Capacity * 100`. Values above 100% indicate severe facility overcrowding.")
        fig_occ = plot_bar_ranking(
            df, x_col='prs_occupancy_rate_pct',
            title="State-Wise Prison Occupancy Rate (%)",
            height=700
        )
        st.plotly_chart(fig_occ, use_container_width=True)
        
    with tab2:
        st.subheader(" Undertrial Share of Total Prison Population (%)")
        st.markdown("**Formula:** `Total Undertrials / Total Inmates * 100`. Demonstrates the legal status breakdown of incarcerated persons.")
        fig_ut = plot_bar_ranking(
            df, x_col='prs_undertrial_share_pct',
            title="State-Wise Undertrial Share (%)",
            height=700
        )
        st.plotly_chart(fig_ut, use_container_width=True)
        
    with tab3:
        st.subheader(" Undertrial Confinement Duration Breakdown (<3 Months to >5 Years)")
        st.markdown("Distribution of pre-trial detention durations for undertrial prisoners as of Dec 31, 2024.")
        fig_dur = plot_detention_duration_stack(df, height=750)
        st.plotly_chart(fig_dur, use_container_width=True)
        
    with tab4:
        st.subheader(" Prison & Undertrial Data Ledger")
        show_cols = [
            'meta_state_ut', 'prs_capacity_total', 'prs_inmates_total',
            'prs_occupancy_rate_pct', 'prs_undertrials_total',
            'prs_undertrial_share_pct', 'prs_undertrial_gt_1year_pct',
            'prs_undertrial_gt_5years_pct'
        ]
        st.dataframe(df[show_cols].sort_values(by='prs_occupancy_rate_pct', ascending=False), use_container_width=True)

if __name__ == "__main__":
    render_page()

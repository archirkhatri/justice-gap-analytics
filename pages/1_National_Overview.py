import streamlit as st
import pandas as pd
from utils.data_loader import load_integrated_data, get_metadata
from utils.metrics import filter_dataset, compute_national_kpis
from utils.visualizations import plot_bar_ranking, plot_workload_vs_disposal

def render_page():
    st.title(" National Criminal Justice Pipeline Overview")
    st.markdown("""
    Welcome to **Justice Gap Analytics**, an integrated analytical framework examining institutional delays 
    and procedural bottlenecks across **Police Investigation (2023)**, **Court Proceedings (2023)**, 
    and **Prison & Undertrial Conditions (2024)** in India.
    """)
    
    # Load data
    df_raw = load_integrated_data()
    meta = get_metadata()
    
    # Sidebar Filters
    st.sidebar.header("Global Dashboard Filters")
    entity_type = st.sidebar.selectbox("Filter Entity Type", ["All", "State", "Union Territory"])
    all_states = sorted(df_raw['meta_state_ut'].unique().tolist())
    selected_states = st.sidebar.multiselect("Select State / UT", all_states, default=[])
    
    df = filter_dataset(df_raw, entity_type, selected_states)
    kpis = compute_national_kpis(df)
    
    if len(df) == 0:
        st.warning("No data available for the selected filters.")
        return

    # Top KPI Metrics Cards
    st.subheader(f"National Pipeline Indicators ({kpis['count_entities']} Jurisdictions Selected)")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            "Police Investigation Workload",
            f"{kpis['pol_total_workload']:,}",
            help="Total cognizable IPC cases investigated by police in 2023"
        )
        st.metric(
            "Police Pendency Rate (PIPR)",
            f"{kpis['pol_pipr_pct']:.1f}%",
            help="Pending cases at end of year as % of eligible workload"
        )
        
    with col2:
        st.metric(
            "Court Trial Workload",
            f"{kpis['crt_total_workload']:,}",
            help="Total criminal cases pending trial in 2023"
        )
        st.metric(
            "Court Clearance Rate",
            f"{kpis['crt_clearance_rate_pct']:.1f}%",
            help="Total court disposals / cases sent for trial * 100"
        )
        
    with col3:
        st.metric(
            "Backlog Horizon (Years)",
            f"{kpis['crt_stock_to_flow_years']:.2f} Yrs",
            help="Years needed to clear pending trial stock at current annual disposal rate"
        )
        st.metric(
            "Effective Conviction Rate",
            f"{kpis['crt_effective_conviction_pct']:.1f}%",
            help="Convictions as % of completed merit trials"
        )
        
    with col4:
        st.metric(
            "Total Prison Inmates",
            f"{kpis['prs_inmates_total']:,}",
            help="Total prisoners incarcerated as of Dec 31, 2024"
        )
        st.metric(
            "National Prison Occupancy",
            f"{kpis['prs_occupancy_rate_pct']:.1f}%",
            help="Total inmates as % of authorized prison capacity"
        )

    st.markdown("---")
    
    # Key Pipeline Callouts
    st.subheader(" Key Pipeline Bottleneck Highlights")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.error(f"""
        **Police Investigation Backlog**  
        - Pending Cases: **{kpis['pol_pending_end_year']:,}**  
        - Substantive Chargesheeting Rate: **{kpis['pol_substantive_csr_pct']:.1f}%**  
        - Highest PIPR: **Manipur (97.2%)**, **Lakshadweep (82.6%)**
        """)
    with c2:
        st.warning(f"""
        **Court Adjudication Stagnation**  
        - Pending Trial Stock: **{kpis['crt_pending_end_year']:,}**  
        - Annual Court Disposals: **{kpis['crt_disposed_total']:,}**  
        - Highest Backlog Horizon: **Bihar (94.1 Yrs)**, **Manipur (81.3 Yrs)**
        """)
    with c3:
        st.info(f"""
        **Correctional & Undertrial Crisis**  
        - Undertrial Share: **{kpis['prs_undertrial_share_pct']:.1f}%** ({kpis['prs_undertrials_total']:,} inmates)  
        - Confined > 1 Year: **{kpis['prs_undertrial_gt_1year_pct']:.1f}%**  
        - Confined > 5 Years: **{kpis['prs_undertrial_gt_5years_pct']:.1f}%**
        """)

    st.markdown("---")
    
    # Visualizations
    st.subheader(" State-Wise Judicial Backlog Horizon (Years to Clear Pending Cases)")
    fig_stf = plot_bar_ranking(
        df, x_col='crt_stock_to_flow_years_derived',
        title="Court Trial Stock-to-Flow Clearance Horizon (Years)",
        height=650
    )
    st.plotly_chart(fig_stf, use_container_width=True)
    
    st.subheader(" Comparison of Workload vs Disposals vs Pending Stock")
    fig_work = plot_workload_vs_disposal(
        df, workload_col='crt_total_cases_for_trial',
        disposal_col='crt_disposed_total', pending_col='crt_pending_end_year',
        title="Top States: Court Trial Workload vs Disposals vs Pending Stock (2023)"
    )
    st.plotly_chart(fig_work, use_container_width=True)

if __name__ == "__main__":
    render_page()

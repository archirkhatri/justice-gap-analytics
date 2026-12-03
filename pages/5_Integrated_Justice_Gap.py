import os
import streamlit as st
import pandas as pd
from utils.data_loader import load_integrated_data
from utils.metrics import filter_dataset, classify_state_archetypes, compute_correlation_matrix
from utils.visualizations import plot_scatter_correlation, plot_correlation_heatmap, plot_bar_ranking

def render_page():
    st.title(" Integrated Justice Gap: Cross-Stage Pipeline Analytics")
    st.markdown("""
    Synthesizes procedural metrics across Police, Courts, and Prisons to examine state-level associations, 
    identify institutional bottleneck archetypes, and evaluate systemic accumulation.
    """)
    
    df_raw = load_integrated_data()
    
    # Sidebar Filters
    st.sidebar.header("Filter Options")
    entity_type = st.sidebar.selectbox("Filter Entity Type", ["All", "State", "Union Territory"], key="int_entity")
    all_states = sorted(df_raw['meta_state_ut'].unique().tolist())
    selected_states = st.sidebar.multiselect("Select State / UT", all_states, key="int_states")
    
    df = filter_dataset(df_raw, entity_type, selected_states)
    
    if len(df) == 0:
        st.warning("No data available for selected filters.")
        return

    # Tabs for Visualizations & Analytics
    tab1, tab2, tab3, tab4 = st.tabs([
        "Cross-Stage Scatter Correlations",
        "Correlation Matrix & Heatmap",
        "Institutional Bottleneck Archetypes",
        "Unified Pipeline Matrix"
    ])
    
    with tab1:
        st.subheader(" Cross-Stage Indicator Scatter Plots")
        st.markdown("**Note:** Evaluates ecological associations at state level, not individual case progression or causation.")
        
        rel_option = st.selectbox(
            "Select Relationship to Analyze",
            [
                "Police Pendency (PIPR %) vs Court Backlog Horizon (Years)",
                "Court Clearance Rate (%) vs Prolonged Undertrials (>5 Years %)",
                "Court Backlog Horizon (Years) vs Prolonged Undertrials (>5 Years %)",
                "Police Pendency (PIPR %) vs Prison Occupancy Rate (%)"
            ]
        )
        
        if rel_option == "Police Pendency (PIPR %) vs Court Backlog Horizon (Years)":
            fig = plot_scatter_correlation(
                df, 'pol_pipr_pct_derived', 'crt_stock_to_flow_years_derived',
                'Police Investigation Pendency Rate (%)', 'Court Backlog Horizon (Years)',
                "Police Pendency (PIPR %) vs Court Stock-to-Flow Horizon (Years)"
            )
            st.plotly_chart(fig, use_container_width=True)
            st.info("Statistically significant positive correlation (Pearson r = +0.3348, p = 0.0459). States with higher police investigation pendency exhibit longer court trial backlog horizons.")
            
        elif rel_option == "Court Clearance Rate (%) vs Prolonged Undertrials (>5 Years %)":
            fig = plot_scatter_correlation(
                df, 'crt_clearance_rate_pct_derived', 'prs_undertrial_gt_5years_pct',
                'Court Clearance Rate (%)', 'Undertrials > 5 Years Share (%)',
                "Court Clearance Rate (%) vs Extreme Prolonged Detention (>5 Years %)"
            )
            st.plotly_chart(fig, use_container_width=True)
            st.info("Statistically significant rank correlation (Spearman rho = -0.3460, p = 0.0387). Lower court clearance rates directly associate with higher shares of extreme long-term undertrial detention.")
            
        elif rel_option == "Court Backlog Horizon (Years) vs Prolonged Undertrials (>5 Years %)":
            fig = plot_scatter_correlation(
                df, 'crt_stock_to_flow_years_derived', 'prs_undertrial_gt_5years_pct',
                'Court Stock-to-Flow Horizon (Years)', 'Undertrials > 5 Years Share (%)',
                "Court Stock-to-Flow Horizon (Years) vs Extreme Prolonged Detention (>5 Years %)"
            )
            st.plotly_chart(fig, use_container_width=True)
            st.info("Highly significant rank correlation (Spearman rho = +0.4938, p = 0.0022). States with longer court backlog clearance horizons accumulate significantly higher proportions of undertrials detained >5 years.")
            
        else:
            fig = plot_scatter_correlation(
                df, 'pol_pipr_pct_derived', 'prs_occupancy_rate_pct',
                'Police Investigation Pendency Rate (%)', 'Prison Occupancy Rate (%)',
                "Police Pendency (PIPR %) vs Prison Occupancy Rate (%)"
            )
            st.plotly_chart(fig, use_container_width=True)
            st.info("Highly significant inverse correlation (Pearson r = -0.4693, p = 0.0039). Higher investigation pendency delays chargesheeting, reducing immediate inmate inflow into prisons.")
            
    with tab2:
        st.subheader(" Comprehensive Cross-Module Correlation Engine")
        pairs = [
            ("Police PIPR %", "pol_pipr_pct_derived", "Court Stock-to-Flow (Yrs)", "crt_stock_to_flow_years_derived"),
            ("Police PIPR %", "pol_pipr_pct_derived", "Prison Occupancy %", "prs_occupancy_rate_pct"),
            ("Police PIPR %", "pol_pipr_pct_derived", "Undertrial Share %", "prs_undertrial_share_pct"),
            ("Court Clearance Rate %", "crt_clearance_rate_pct_derived", "Undertrials >5 Yrs %", "prs_undertrial_gt_5years_pct"),
            ("Court Stock-to-Flow (Yrs)", "crt_stock_to_flow_years_derived", "Undertrials >5 Yrs %", "prs_undertrial_gt_5years_pct"),
            ("Prison Occupancy %", "prs_occupancy_rate_pct", "Undertrial Share %", "prs_undertrial_share_pct"),
            ("Undertrials >1 Yr %", "prs_undertrial_gt_1year_pct", "Undertrials >5 Yrs %", "prs_undertrial_gt_5years_pct")
        ]
        
        corr_df = compute_correlation_matrix(df, pairs)
        st.dataframe(corr_df, use_container_width=True)
        
        fig_hm = plot_correlation_heatmap(corr_df)
        st.plotly_chart(fig_hm, use_container_width=True)
        
    with tab3:
        st.subheader(" State Bottleneck Archetype Classification")
        df_arch = classify_state_archetypes(df)
        
        arch_counts = df_arch['bottleneck_archetype'].value_counts().reset_index()
        arch_counts.columns = ['Archetype', 'State Count']
        
        st.dataframe(arch_counts, use_container_width=True)
        
        sel_arch = st.selectbox("Filter States by Archetype", ["All"] + list(arch_counts['Archetype'].unique()))
        if sel_arch != "All":
            show_arch_df = df_arch[df_arch['bottleneck_archetype'] == sel_arch]
        else:
            show_arch_df = df_arch
            
        show_cols = [
            'meta_state_ut', 'bottleneck_archetype', 'pol_pipr_pct_derived',
            'pol_substantive_csr_pct_derived', 'crt_clearance_rate_pct_derived',
            'crt_stock_to_flow_years_derived', 'prs_occupancy_rate_pct', 'prs_undertrial_gt_5years_pct'
        ]
        st.dataframe(show_arch_df[show_cols], use_container_width=True)
        
    with tab4:
        st.subheader(" Unified Pipeline Matrix (All 3 Institutional Stages)")
        matrix_cols = [
            'meta_state_ut', 'meta_entity_type',
            'pol_pipr_pct_derived', 'pol_substantive_csr_pct_derived',
            'crt_clearance_rate_pct_derived', 'crt_stock_to_flow_years_derived', 'crt_ecr_merits_pct_derived',
            'prs_occupancy_rate_pct', 'prs_undertrial_share_pct', 'prs_undertrial_gt_5years_pct'
        ]
        st.dataframe(df[matrix_cols].sort_values(by='crt_stock_to_flow_years_derived', ascending=False), use_container_width=True)

    # =========================================================================
    # Composite Justice Gap Index: Research Visualizations
    # =========================================================================
    st.divider()
    st.header("Composite Justice Gap Index: Research Visualizations")
    st.markdown(
        "The charts below present exploratory research findings from the 7-indicator composite index "
        "combining Police (2023), Court (2023), and Prison (2024) metrics across all 36 Indian States and Union Territories."
    )

    img_dir = os.path.join("assets", "images")

    # 1. Overall Composite Justice Gap Index Rankings
    st.subheader("1. Overall Composite Justice Gap Index Rankings")
    st.markdown(
        "Ranks all 36 States and Union Territories on a dimension-balanced composite scale from 0 (lowest gap) "
        "to 100 (highest gap). Manipur (77.9), Bihar (61.5), and Meghalaya (60.4) record the highest systemic "
        "justice gaps, while Kerala (25.6), Gujarat (28.1), and Assam (28.3) record the lowest."
    )
    img1_path = os.path.join(img_dir, "justice_gap_composite_index_rankings.png")
    if os.path.exists(img1_path):
        st.image(
            img1_path,
            caption="Source: NCRB CII 2023 (Police/Court) & PSI 2024 (Prisons) | Research-created exploratory measure.",
            use_container_width=True,
        )
    else:
        st.warning(f"Image not found: {img1_path}")

    st.markdown("---")

    # 2. Sensitivity Analysis: Stability Across Weighting Methodologies
    st.subheader("2. Sensitivity Analysis: Stability Across Weighting Methodologies")
    st.markdown(
        "Tests how sensitive state rankings are to the choice of weighting method by comparing the baseline "
        "Dimension-Balanced scheme against Equal Weighting (Spearman ρ = 0.98), Entropy Weighting (ρ = 0.95), "
        "and PCA Weighting (ρ = 0.85). Points closer to the dashed 1:1 line indicate higher rank stability."
    )
    img2_path = os.path.join(img_dir, "justice_gap_sensitivity_analysis.png")
    if os.path.exists(img2_path):
        st.image(
            img2_path,
            caption="Source: Sensitivity analysis of integrated 7-indicator dataset (N = 36 States/UTs).",
            use_container_width=True,
        )
    else:
        st.warning(f"Image not found: {img2_path}")

    st.markdown("---")

    # 3. State-wise Police, Court and Prison Bottlenecks
    st.subheader("3. State-wise Police, Court and Prison Bottlenecks")
    st.markdown(
        "Breaks down the composite score into Police, Court, and Prison sub-indices (0–100) for the top 10 "
        "States and Union Territories with the highest Justice Gap scores. This highlights how the primary "
        "institutional bottleneck differs across states—for example, Bihar is heavily court-driven, whereas "
        "Delhi, Jammu & Kashmir, and Maharashtra are predominantly prison-driven."
    )
    img3_path = os.path.join(img_dir, "justice_gap_pillar_breakdown.png")
    if os.path.exists(img3_path):
        st.image(
            img3_path,
            caption="Source: Integrated NCRB (2023) and PSI (2024) Data | Research-created measure.",
            use_container_width=True,
        )
    else:
        st.warning(f"Image not found: {img3_path}")

if __name__ == "__main__":
    render_page()
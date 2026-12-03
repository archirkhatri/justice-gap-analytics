import numpy as np
import pandas as pd
from scipy import stats

def filter_dataset(df, selected_entity_type="All", selected_states=None):
    """
    Filters the dataset dynamically based on entity type and user-selected State/UTs.
    """
    filtered_df = df.copy()
    
    if selected_entity_type != "All":
        filtered_df = filtered_df[filtered_df['meta_entity_type'] == selected_entity_type]
        
    if selected_states and len(selected_states) > 0:
        filtered_df = filtered_df[filtered_df['meta_state_ut'].isin(selected_states)]
        
    return filtered_df

def compute_national_kpis(df):
    """
    Calculates aggregated national/filtered pipeline KPIs from raw state totals.
    Uses exact mathematical denominators rather than simple column averages.
    """
    if len(df) == 0:
        return {}
        
    # Police Totals
    total_pol_workload = df['pol_total_workload'].sum()
    total_pol_pending = df['pol_pending_end_year'].sum()
    total_pol_eligible = df['pol_eligible_workload'].sum()
    total_pol_disposed = df['pol_disposed_total'].sum()
    total_pol_cs = df['pol_chargesheets_total'].sum()
    
    pipr_pct = (total_pol_pending / total_pol_eligible * 100) if total_pol_eligible > 0 else 0
    idr_pct = (total_pol_disposed / total_pol_workload * 100) if total_pol_workload > 0 else 0
    substantive_csr_pct = (total_pol_cs / total_pol_workload * 100) if total_pol_workload > 0 else 0
    
    # Court Totals
    total_crt_workload = df['crt_total_cases_for_trial'].sum()
    total_crt_sent = df['crt_cases_sent_for_trial'].sum()
    total_crt_disposed = df['crt_disposed_total'].sum()
    total_crt_pending = df['crt_pending_end_year'].sum()
    total_crt_convicted = df['crt_cases_convicted_total'].sum()
    total_crt_merits = df['crt_trials_completed_merits'].sum()
    
    court_clearance_pct = (total_crt_disposed / total_crt_sent * 100) if total_crt_sent > 0 else 0
    stock_to_flow_years = (total_crt_pending / total_crt_disposed) if total_crt_disposed > 0 else 0
    effective_conviction_pct = (total_crt_convicted / total_crt_merits * 100) if total_crt_merits > 0 else 0
    
    # Prison Totals
    total_capacity = df['prs_capacity_total'].sum()
    total_inmates = df['prs_inmates_total'].sum()
    total_undertrials = df['prs_undertrials_total'].sum()
    total_overcrowding_headcount = max(0, total_inmates - total_capacity)
    
    prs_occupancy_pct = (total_inmates / total_capacity * 100) if total_capacity > 0 else 0
    prs_undertrial_share_pct = (total_undertrials / total_inmates * 100) if total_inmates > 0 else 0
    
    # Confinement Durations
    ut_gt_1y = df['prs_undertrials_gt_1year'].sum()
    ut_gt_5y = df['prs_undertrials_gt_5years'].sum()
    ut_gt_1y_pct = (ut_gt_1y / total_undertrials * 100) if total_undertrials > 0 else 0
    ut_gt_5y_pct = (ut_gt_5y / total_undertrials * 100) if total_undertrials > 0 else 0
    
    return {
        "count_entities": len(df),
        "pol_total_workload": int(total_pol_workload),
        "pol_pending_end_year": int(total_pol_pending),
        "pol_pipr_pct": pipr_pct,
        "pol_idr_pct": idr_pct,
        "pol_substantive_csr_pct": substantive_csr_pct,
        "crt_total_workload": int(total_crt_workload),
        "crt_pending_end_year": int(total_crt_pending),
        "crt_disposed_total": int(total_crt_disposed),
        "crt_clearance_rate_pct": court_clearance_pct,
        "crt_stock_to_flow_years": stock_to_flow_years,
        "crt_effective_conviction_pct": effective_conviction_pct,
        "prs_capacity_total": int(total_capacity),
        "prs_inmates_total": int(total_inmates),
        "prs_undertrials_total": int(total_undertrials),
        "prs_overcrowding_headcount": int(total_overcrowding_headcount),
        "prs_occupancy_rate_pct": prs_occupancy_pct,
        "prs_undertrial_share_pct": prs_undertrial_share_pct,
        "prs_undertrial_gt_1year_pct": ut_gt_1y_pct,
        "prs_undertrial_gt_5years_pct": ut_gt_5y_pct,
    }

def classify_state_archetypes(df):
    """
    Classifies each State/UT into institutional bottleneck archetypes.
    """
    df_arch = df.copy()
    
    def get_archetype(row):
        cr = row['crt_clearance_rate_pct_derived']
        stf = row['crt_stock_to_flow_years_derived']
        pipr = row['pol_pipr_pct_derived']
        csr = row['pol_substantive_csr_pct_derived']
        occ = row['prs_occupancy_rate_pct']
        ut_5y = row['prs_undertrial_gt_5years_pct']
        
        if cr < 50 and stf > 20:
            return "Type 1: Severe Multi-Stage Paralysis"
        elif pipr > 60 and csr < 35:
            return "Type 2: Police Investigation Gridlock"
        elif csr > 80 and occ > 130:
            return "Type 3: High-Flow Undertrial Crisis"
        elif cr < 90 and ut_5y > 4:
            return "Type 4: Judicial Trial Stagnation"
        else:
            return "Type 5: Balanced / Moderate System"
            
    df_arch['bottleneck_archetype'] = df_arch.apply(get_archetype, axis=1)
    return df_arch

def compute_correlation_matrix(df, pairs):
    """
    Computes Pearson r and Spearman rho correlations for specified variable pairs.
    """
    results = []
    
    for label1, col1, label2, col2 in pairs:
        x = df[col1].values
        y = df[col2].values
        
        if len(x) > 3:
            r, p_pearson = stats.pearsonr(x, y)
            rho, p_spearman = stats.spearmanr(x, y)
            
            sig_p = "Yes (p<0.05)" if p_pearson < 0.05 else "No"
            sig_s = "Yes (p<0.05)" if p_spearman < 0.05 else "No"
            
            results.append({
                "Stage A Indicator": label1,
                "Stage B Indicator": label2,
                "Pearson r": round(r, 4),
                "Pearson p-value": round(p_pearson, 4),
                "Pearson Sig.": sig_p,
                "Spearman rho": round(rho, 4),
                "Spearman p-value": round(p_spearman, 4),
                "Spearman Sig.": sig_s
            })
            
    return pd.DataFrame(results)

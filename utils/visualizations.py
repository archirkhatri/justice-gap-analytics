import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Color Palette Constants
NAVY = "#1B365D"
TEAL = "#008080"
AMBER = "#CC5500"
RED = "#D9534F"
SLATE = "#4B6B94"
LIGHT_BG = "#F8F9FA"

def apply_chart_theme(fig, title=""):
    """Applies a consistent, clean publication theme to Plotly figures."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=NAVY, family="sans-serif")),
        margin=dict(l=40, r=40, t=50, b=40),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="sans-serif", size=12, color="#333333"),
        xaxis=dict(showgrid=True, gridcolor="#EBEBEB", linecolor="#CCCCCC"),
        yaxis=dict(showgrid=True, gridcolor="#EBEBEB", linecolor="#CCCCCC"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    return fig

def plot_bar_ranking(df, x_col, y_col='meta_state_ut', title="", color_col=None, height=700, orientation='h'):
    """
    Creates a ranked bar chart of state-wise indicators.
    """
    sorted_df = df.sort_values(by=x_col, ascending=(orientation == 'h'))
    
    fig = px.bar(
        sorted_df,
        x=x_col if orientation == 'h' else y_col,
        y=y_col if orientation == 'h' else x_col,
        color=color_col if color_col else x_col,
        color_continuous_scale=px.colors.sequential.Viridis,
        orientation=orientation,
        hover_data=['meta_state_ut', 'meta_entity_type', x_col],
        text=x_col
    )
    
    fig.update_traces(texttemplate='%{text:.1f}', textposition='outside' if orientation == 'h' else 'auto')
    fig.update_layout(height=height, coloraxis_showscale=False)
    return apply_chart_theme(fig, title)

def plot_workload_vs_disposal(df, workload_col, disposal_col, pending_col, title="Workload vs Disposal"):
    """
    Grouped bar chart comparing total workload, annual disposal, and pending stock across states.
    """
    top15 = df.sort_values(by=workload_col, ascending=False).head(15)
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=top15['meta_state_ut'], y=top15[workload_col],
        name='Total Workload', marker_color=NAVY
    ))
    fig.add_trace(go.Bar(
        x=top15['meta_state_ut'], y=top15[disposal_col],
        name='Annual Disposals', marker_color=TEAL
    ))
    fig.add_trace(go.Bar(
        x=top15['meta_state_ut'], y=top15[pending_col],
        name='Pending End of Year', marker_color=AMBER
    ))
    
    fig.update_layout(barmode='group', height=500, xaxis_tickangle=-45)
    return apply_chart_theme(fig, title)

def plot_stacked_outcomes(df, outcome_cols, outcome_names, title="", y_col='meta_state_ut', height=750):
    """
    Stacked 100% percentage bar chart showing procedural outcome distributions.
    """
    sorted_df = df.copy()
    total_val = sorted_df[outcome_cols].sum(axis=1)
    
    fig = go.Figure()
    colors = [TEAL, SLATE, AMBER, RED, "#6C757D", "#20C997"]
    
    for i, col in enumerate(outcome_cols):
        pct_val = (sorted_df[col] / total_val * 100).fillna(0)
        fig.add_trace(go.Bar(
            y=sorted_df[y_col],
            x=pct_val,
            name=outcome_names[i],
            orientation='h',
            marker_color=colors[i % len(colors)],
            customdata=sorted_df[col],
            hovertemplate=f"<b>%{{y}}</b><br>{outcome_names[i]}: %{{x:.1f}}% (%{{customdata:,}} cases)<extra></extra>"
        ))
        
    fig.update_layout(barmode='stack', height=height, xaxis=dict(title='Share of Outcomes (%)', range=[0, 100]))
    return apply_chart_theme(fig, title)

def plot_scatter_correlation(df, x_col, y_col, x_label, y_label, title="", hover_col='meta_state_ut'):
    """
    Creates an interactive scatter plot with OLS trendline for cross-stage correlation.
    """
    fig = px.scatter(
        df,
        x=x_col,
        y=y_col,
        text=hover_col,
        color='meta_entity_type',
        color_discrete_map={'State': NAVY, 'Union Territory': AMBER},
        trendline="ols",
        trendline_color_override=RED,
        labels={x_col: x_label, y_col: y_label},
        hover_data=['meta_state_ut', x_col, y_col]
    )
    
    fig.update_traces(textposition='top center', marker=dict(size=10, opacity=0.8))
    fig.update_layout(height=550)
    return apply_chart_theme(fig, title)

def plot_detention_duration_stack(df, height=750):
    """
    Creates a stacked bar chart of undertrial confinement duration distribution.
    """
    duration_cols = [
        'prs_upto_3_months', 'prs_3_to_6_months', 'prs_6_to_12_months',
        'prs_1_to_2_years', 'prs_2_to_3_years', 'prs_3_to_5_years', 'prs_above_5_years'
    ]
    duration_labels = [
        '< 3 Months', '3 - 6 Months', '6 - 12 Months',
        '1 - 2 Years', '2 - 3 Years', '3 - 5 Years', '> 5 Years'
    ]
    
    colors = ['#E3F2FD', '#90CAF9', '#42A5F5', '#FFCA28', '#FFA726', '#FF7043', '#D32F2F']
    
    total_ut = df[duration_cols].sum(axis=1)
    
    fig = go.Figure()
    for i, col in enumerate(duration_cols):
        pct_val = (df[col] / total_ut * 100).fillna(0)
        fig.add_trace(go.Bar(
            y=df['meta_state_ut'],
            x=pct_val,
            name=duration_labels[i],
            orientation='h',
            marker_color=colors[i],
            customdata=df[col],
            hovertemplate=f"<b>%{{y}}</b><br>{duration_labels[i]}: %{{x:.1f}}% (%{{customdata:,}} undertrials)<extra></extra>"
        ))
        
    fig.update_layout(
        barmode='stack', height=height,
        title="Undertrial Population Confinement Duration Distribution by State/UT",
        xaxis=dict(title="Share of Total Undertrials (%)", range=[0, 100])
    )
    return apply_chart_theme(fig, "Undertrial Confinement Duration Breakdown")

def plot_correlation_heatmap(corr_df, title="Cross-Module Correlation Matrix"):
    """
    Plots a heatmap of Spearman rank correlations across pipeline indicators.
    """
    if len(corr_df) == 0:
        fig = go.Figure()
        fig.update_layout(title="Insufficient data for correlation heatmap")
        return fig
        
    labels_a = corr_df['Stage A Indicator'].tolist()
    labels_b = corr_df['Stage B Indicator'].tolist()
    vals = corr_df['Spearman rho'].values
    
    unique_labels = sorted(list(set(labels_a + labels_b)))
    matrix = pd.DataFrame(index=unique_labels, columns=unique_labels, data=np.nan)
    
    for i in range(len(unique_labels)):
        matrix.iloc[i, i] = 1.0
        
    for _, row in corr_df.iterrows():
        a = row['Stage A Indicator']
        b = row['Stage B Indicator']
        r = row['Spearman rho']
        matrix.loc[a, b] = r
        matrix.loc[b, a] = r
        
    fig = px.imshow(
        matrix.astype(float).values,
        x=matrix.columns,
        y=matrix.index,
        color_continuous_scale='RdBu_r',
        zmin=-1.0, zmax=1.0,
        text_auto='.2f',
        aspect="auto"
    )
    fig.update_layout(height=500)
    return apply_chart_theme(fig, title)

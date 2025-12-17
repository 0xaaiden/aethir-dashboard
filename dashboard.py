#!/usr/bin/env python3
"""
Aethir Dashboard - Interactive Data Visualization
A beautiful Streamlit dashboard for visualizing Aethir protocol metrics.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from pathlib import Path
from datetime import datetime
import os

# Page configuration
st.set_page_config(
    page_title="Aethir Dashboard",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for light mode styling
st.markdown("""
<style>
    /* Light mode base */
    .stApp {
        background-color: #f8f9fa;
    }
    
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .sub-header {
        font-size: 1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    /* Metric cards styling */
    div[data-testid="stMetric"] {
        background-color: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #667eea;
    }
    
    div[data-testid="stMetricValue"] {
        font-size: 1.5rem;
        font-weight: 700;
        color: #333;
    }
    
    div[data-testid="stMetricLabel"] {
        color: #666;
        font-weight: 500;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: white;
        border-right: 1px solid #e0e0e0;
    }
    
    section[data-testid="stSidebar"] .stRadio > label {
        color: #333;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #333 !important;
    }
    
    /* Cards and containers */
    .stDataFrame {
        background-color: white;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Plotly chart backgrounds */
    .js-plotly-plot {
        background-color: white !important;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .block-container {
        padding-top: 2rem;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: white;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Light mode plotly template
PLOTLY_TEMPLATE = {
    'layout': {
        'paper_bgcolor': 'white',
        'plot_bgcolor': '#f8f9fa',
        'font': {'color': '#333'},
        'xaxis': {'gridcolor': '#e0e0e0', 'linecolor': '#e0e0e0'},
        'yaxis': {'gridcolor': '#e0e0e0', 'linecolor': '#e0e0e0'},
    }
}

# Data directory
DATA_DIR = Path("data/raw")

# Color palette for charts
COLORS = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe', '#43e97b', '#38f9d7']


def load_json_data(filename: str):
    """Load data from a JSON file."""
    filepath = DATA_DIR / f"{filename}.json"
    if filepath.exists():
        with open(filepath) as f:
            return json.load(f)
    return None


def format_number(num, decimals=2):
    """Format large numbers with K, M, B suffixes."""
    if num is None:
        return "N/A"
    if isinstance(num, str):
        try:
            num = float(num)
        except:
            return num
    
    if abs(num) >= 1_000_000_000:
        return f"{num/1_000_000_000:.{decimals}f}B"
    elif abs(num) >= 1_000_000:
        return f"{num/1_000_000:.{decimals}f}M"
    elif abs(num) >= 1_000:
        return f"{num/1_000:.{decimals}f}K"
    else:
        return f"{num:,.{decimals}f}"


def apply_chart_style(fig, title=None):
    """Apply consistent light mode styling to plotly charts."""
    fig.update_layout(
        paper_bgcolor='white',
        plot_bgcolor='#f8f9fa',
        font=dict(color='#333', family='Inter, sans-serif'),
        title=dict(font=dict(size=16, color='#333')),
        legend=dict(bgcolor='rgba(255,255,255,0.8)'),
        xaxis=dict(gridcolor='#e0e0e0', linecolor='#e0e0e0', tickfont=dict(color='#666')),
        yaxis=dict(gridcolor='#e0e0e0', linecolor='#e0e0e0', tickfont=dict(color='#666')),
        margin=dict(l=40, r=40, t=60, b=40),
    )
    if title:
        fig.update_layout(title=title)
    return fig


def main():
    # Header
    st.markdown('<h1 class="main-header">🌐 Aethir Protocol Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Real-time metrics and analytics for the Aethir decentralized GPU network</p>', unsafe_allow_html=True)
    
    # Check if data exists
    if not DATA_DIR.exists():
        st.error("⚠️ Data directory not found. Please run the scraper first: `python scraper.py`")
        st.stop()
    
    # Load all data
    overview = load_json_data("overview")
    overview_info = load_json_data("overview-info")
    total_revenue = load_json_data("total-network-revenue")
    total_transactions = load_json_data("total-on-chain-transactions")
    total_computed = load_json_data("total-computed-hours")
    total_rendering = load_json_data("total-rendering-hours")
    staked_ai = load_json_data("total-staked-by-ai-device")
    staked_gaming = load_json_data("total-staked-by-gaming-device")
    staked_idc = load_json_data("total-staked-by-idc-device")
    staked_edge = load_json_data("total-staked-by-edge-device")
    gpu_info = load_json_data("gpu-info-list")
    spec_container = load_json_data("spec-statis-container")
    checker_nodes = load_json_data("checker-nodes-info")
    staking_info = load_json_data("staking-info")
    mining_rewards = load_json_data("total-mining-rewards-chart-data")
    historical_revenue = load_json_data("historical-network-revenue")
    compute_purchases = load_json_data("compute-purchases")
    weekly_compute = load_json_data("weekly-compute-hours")
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🌐 Aethir Dashboard")
        st.divider()
        
        page = st.radio(
            "📍 Navigation",
            ["📊 Overview", "💰 Staking Analytics", "🖥️ GPU Network", "📈 Historical Data", "🔍 Raw Data Explorer"],
            label_visibility="collapsed"
        )
        
        st.divider()
        st.markdown("### 🔄 Data Refresh")
        if st.button("🔄 Refresh Data", use_container_width=True):
            with st.spinner("Scraping latest data..."):
                os.system("python scraper.py")
            st.success("Data refreshed!")
            st.rerun()
        
        st.divider()
        st.markdown("### ℹ️ About")
        st.markdown("""
        This dashboard visualizes data from the 
        [Aethir Protocol](https://aethir.com) - 
        a decentralized cloud computing platform.
        """)
        
        if overview:
            st.info(f"📅 **Last Updated:** {overview.get('settleDate', 'N/A')}")
    
    # Main content based on selected page
    if page == "📊 Overview":
        show_overview(overview, overview_info, total_revenue, total_transactions, 
                     total_computed, total_rendering, checker_nodes, staking_info)
    
    elif page == "💰 Staking Analytics":
        show_staking(staked_ai, staked_gaming, staked_idc, staked_edge, 
                    staking_info, spec_container)
    
    elif page == "🖥️ GPU Network":
        show_gpu_network(gpu_info, spec_container)
    
    elif page == "📈 Historical Data":
        show_historical(mining_rewards, historical_revenue, compute_purchases, weekly_compute)
    
    elif page == "🔍 Raw Data Explorer":
        show_raw_data()


def show_overview(overview, overview_info, total_revenue, total_transactions, 
                 total_computed, total_rendering, checker_nodes, staking_info):
    """Display the overview dashboard."""
    
    st.header("📊 Network Overview")
    
    # Top metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if total_revenue:
            st.metric(
                "💵 Total Network Revenue",
                f"${format_number(total_revenue)}",
                help="Total revenue generated by the network"
            )
    
    with col2:
        if total_transactions:
            st.metric(
                "🔗 On-Chain Transactions",
                format_number(total_transactions, 0),
                help="Total number of on-chain transactions"
            )
    
    with col3:
        if total_computed:
            st.metric(
                "⚡ Computed Hours",
                format_number(total_computed),
                help="Total GPU compute hours"
            )
    
    with col4:
        if total_rendering:
            st.metric(
                "🎨 Rendering Hours",
                format_number(total_rendering),
                help="Total rendering hours"
            )
    
    st.divider()
    
    # Overview details row
    if overview:
        st.subheader("🎯 Daily Overview")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "📅 Settlement Date",
                overview.get("settleDate", "N/A")
            )
        
        with col2:
            reward_total = overview.get("rewardTotal", 0)
            st.metric(
                "🏆 Daily Rewards",
                f"{format_number(float(reward_total))} ATH"
            )
        
        with col3:
            st.metric(
                "📱 Active Devices",
                format_number(overview.get("validDeviceCount", 0), 0)
            )
        
        with col4:
            avg_reward = overview.get("avrRewardPerDevice", 0)
            st.metric(
                "💎 Avg Reward/Device",
                f"{avg_reward} ATH"
            )
    
    # Market info row
    if overview_info:
        st.divider()
        st.subheader("📈 Market Information")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            market_cap = overview_info.get("marketCap", 0)
            st.metric(
                "💰 Market Cap",
                f"${format_number(market_cap)}"
            )
        
        with col2:
            fdv = overview_info.get("fdv", 0)
            st.metric(
                "📊 FDV",
                f"${format_number(fdv)}"
            )
        
        with col3:
            volume = overview_info.get("volume24h", 0)
            vol_change = overview_info.get("volumeChange24hPercentage", 0)
            st.metric(
                "📈 24h Volume",
                f"${format_number(volume)}",
                f"{vol_change:.2f}%"
            )
        
        with col4:
            holders = overview_info.get("holdersTotal", 0)
            st.metric(
                "👥 Total Holders",
                format_number(holders, 0)
            )
    
    st.divider()
    
    # Checker Nodes Info
    if checker_nodes:
        st.subheader("🔍 Checker Nodes")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "🔗 Checker Nodes",
                format_number(checker_nodes.get("numberCheckerNodes", 0), 0)
            )
        
        with col2:
            st.metric(
                "👥 Delegated Checkers",
                format_number(checker_nodes.get("numberDelegatedCheckers", 0), 0)
            )
        
        with col3:
            st.metric(
                "✅ Daily Checks",
                format_number(checker_nodes.get("dailyChecksConducted", 0), 0)
            )
        
        with col4:
            st.metric(
                "⏱️ Running Hours",
                format_number(checker_nodes.get("totalRunningHours", 0))
            )
        
        # Rewards breakdown
        if "rewardDistributed" in checker_nodes:
            rewards = checker_nodes["rewardDistributed"]
            
            col1, col2 = st.columns(2)
            
            with col1:
                reward_data = {
                    'Category': ['Base Rewards', 'Bonus Rewards', 'Airdrop Rewards'],
                    'Amount': [
                        float(rewards.get('baseRewardTotal', 0)),
                        float(rewards.get('bonusRewardTotal', 0)),
                        float(rewards.get('airdropRewardTotal', 0))
                    ]
                }
                df_rewards = pd.DataFrame(reward_data)
                
                fig = px.pie(
                    df_rewards,
                    values='Amount',
                    names='Category',
                    title="Reward Distribution",
                    color_discrete_sequence=COLORS[:3]
                )
                fig = apply_chart_style(fig)
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(height=350)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.bar(
                    df_rewards,
                    x='Category',
                    y='Amount',
                    title="Rewards by Category (ATH)",
                    color='Category',
                    color_discrete_sequence=COLORS[:3]
                )
                fig = apply_chart_style(fig)
                fig.update_layout(height=350, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)


def show_staking(staked_ai, staked_gaming, staked_idc, staked_edge, staking_info, spec_container):
    """Display staking analytics."""
    
    st.header("💰 Staking Analytics")
    
    # Staking by device type
    staking_data = []
    
    if staked_ai and isinstance(staked_ai, dict):
        staking_data.append({
            "Category": "AI Devices",
            "Total Staked": float(staked_ai.get("totalStaked", 0)),
            "Type": staked_ai.get("stakeType", "AI")
        })
    
    if staked_gaming and isinstance(staked_gaming, dict):
        staking_data.append({
            "Category": "Gaming Devices",
            "Total Staked": float(staked_gaming.get("totalStaked", 0)),
            "Type": staked_gaming.get("stakeType", "Gaming")
        })
    
    if staked_idc and isinstance(staked_idc, dict):
        staking_data.append({
            "Category": "IDC Devices",
            "Total Staked": float(staked_idc.get("totalStaked", 0)),
            "Type": staked_idc.get("stakeType", "IDC")
        })
    
    if staked_edge and isinstance(staked_edge, dict):
        staking_data.append({
            "Category": "Edge Devices",
            "Total Staked": float(staked_edge.get("totalStaked", 0)),
            "Type": staked_edge.get("stakeType", "Edge")
        })
    
    if staking_data:
        df_staking = pd.DataFrame(staking_data)
        total_staked = df_staking["Total Staked"].sum()
        
        # Top metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "🔒 Total Staked",
                f"{format_number(total_staked)} ATH",
                help="Total ATH tokens staked across all device types"
            )
        
        with col2:
            if staking_info:
                st.metric(
                    "📈 AI APR",
                    f"{staking_info.get('aiAPR', 0):.2f}%"
                )
        
        with col3:
            if staking_info:
                st.metric(
                    "🎮 Gaming APR",
                    f"{staking_info.get('gamingAPR', 0):.2f}%"
                )
        
        with col4:
            if staking_info:
                st.metric(
                    "🏆 Total Rewards",
                    f"{format_number(staking_info.get('totalReward', 0))} ATH"
                )
        
        st.divider()
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                df_staking,
                values="Total Staked",
                names="Category",
                title="Staking Distribution by Device Type",
                color_discrete_sequence=COLORS
            )
            fig = apply_chart_style(fig)
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                df_staking,
                x="Category",
                y="Total Staked",
                title="Total Staked by Device Type",
                color="Category",
                color_discrete_sequence=COLORS
            )
            fig = apply_chart_style(fig)
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Spec Container Stats
    if spec_container and isinstance(spec_container, list):
        st.subheader("📦 Container Staking by Specification")
        
        df_spec = pd.DataFrame(spec_container)
        
        # Filter to specs with activity
        df_active = df_spec[(df_spec['stakeTotal'] > 0) | (df_spec['unstakeTotal'] > 0)].copy()
        
        if not df_active.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                # Top staked specs
                top_staked = df_active.nlargest(10, 'stakeTotal')
                fig = px.bar(
                    top_staked,
                    x='specName',
                    y='stakeTotal',
                    title="Top 10 Staked Specifications",
                    color='stakeTotal',
                    color_continuous_scale='Viridis'
                )
                fig = apply_chart_style(fig)
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Stake vs Unstake comparison
                df_compare = df_active.nlargest(10, 'stakeTotal')[['specName', 'stakeTotal', 'unstakeTotal']]
                fig = go.Figure()
                fig.add_trace(go.Bar(name='Staked', x=df_compare['specName'], y=df_compare['stakeTotal'], marker_color='#667eea'))
                fig.add_trace(go.Bar(name='Unstaked', x=df_compare['specName'], y=df_compare['unstakeTotal'], marker_color='#f5576c'))
                fig = apply_chart_style(fig, title="Stake vs Unstake Comparison")
                fig.update_layout(barmode='group', height=400)
                st.plotly_chart(fig, use_container_width=True)
            
            # Data table
            with st.expander("📋 View All Active Specifications"):
                st.dataframe(
                    df_active[['specName', 'spec', 'stakeTotal', 'unstakeTotal']].sort_values('stakeTotal', ascending=False),
                    use_container_width=True,
                    hide_index=True
                )


def show_gpu_network(gpu_info, spec_container):
    """Display GPU network information."""
    
    st.header("🖥️ GPU Network")
    
    if gpu_info and isinstance(gpu_info, list):
        df_gpu = pd.DataFrame(gpu_info)
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "🎮 GPU Types",
                len(df_gpu),
                help="Total number of GPU specifications"
            )
        
        with col2:
            total_tflops = df_gpu['tflops'].sum()
            st.metric(
                "⚡ Total TFLOPS",
                format_number(total_tflops),
                help="Total theoretical compute power"
            )
        
        with col3:
            resource_pools = df_gpu['resourcePool'].nunique()
            st.metric(
                "🏊 Resource Pools",
                resource_pools,
                help="Number of distinct resource pools"
            )
        
        with col4:
            avg_k = df_gpu['k'].astype(float).mean()
            st.metric(
                "📊 Avg K Factor",
                f"{avg_k:.2f}",
                help="Average K factor across all GPUs"
            )
        
        st.divider()
        
        # Filters
        col1, col2 = st.columns(2)
        with col1:
            resource_pool_filter = st.multiselect(
                "Filter by Resource Pool",
                options=df_gpu['resourcePool'].unique(),
                default=df_gpu['resourcePool'].unique()
            )
        
        with col2:
            min_tflops = st.slider(
                "Minimum TFLOPS",
                min_value=0.0,
                max_value=float(df_gpu['tflops'].max()),
                value=0.0
            )
        
        # Apply filters
        df_filtered = df_gpu[
            (df_gpu['resourcePool'].isin(resource_pool_filter)) &
            (df_gpu['tflops'] >= min_tflops)
        ]
        
        st.divider()
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            # TFLOPS distribution by resource pool
            pool_stats = df_filtered.groupby('resourcePool').agg({
                'tflops': 'sum',
                'specName': 'count'
            }).reset_index()
            pool_stats.columns = ['Resource Pool', 'Total TFLOPS', 'GPU Count']
            
            fig = px.pie(
                pool_stats,
                values='Total TFLOPS',
                names='Resource Pool',
                title="TFLOPS Distribution by Resource Pool",
                color_discrete_sequence=COLORS
            )
            fig = apply_chart_style(fig)
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # GPU count by resource pool
            fig = px.bar(
                pool_stats,
                x='Resource Pool',
                y='GPU Count',
                title="GPU Types by Resource Pool",
                color='Resource Pool',
                color_discrete_sequence=COLORS
            )
            fig = apply_chart_style(fig)
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        # Top GPUs table
        st.subheader("🏆 Top GPUs by TFLOPS")
        top_gpus = df_filtered.nlargest(20, 'tflops')[['specName', 'gpu', 'tflops', 'gpuMem', 'gpuCards', 'k', 'resourcePool']]
        st.dataframe(top_gpus, use_container_width=True, hide_index=True)
        
        # Scatter plot
        st.subheader("📊 GPU Comparison: TFLOPS vs K Factor")
        df_filtered_copy = df_filtered.copy()
        df_filtered_copy['k_float'] = df_filtered_copy['k'].astype(float)
        df_filtered_copy['gpuCards_safe'] = df_filtered_copy['gpuCards'].apply(lambda x: max(x, 0.1) if pd.notnull(x) else 1)
        
        fig = px.scatter(
            df_filtered_copy,
            x='tflops',
            y='k_float',
            size='gpuCards_safe',
            color='resourcePool',
            hover_name='specName',
            title="TFLOPS vs K Factor (size = GPU cards)",
            labels={'tflops': 'TFLOPS', 'k_float': 'K Factor'},
            color_discrete_sequence=COLORS
        )
        fig = apply_chart_style(fig)
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)


def show_historical(mining_rewards, historical_revenue, compute_purchases, weekly_compute):
    """Display historical data and trends."""
    
    st.header("📈 Historical Data & Trends")
    
    # Weekly Compute Hours Chart
    if weekly_compute and isinstance(weekly_compute, list):
        st.subheader("📅 Weekly Compute Hours")
        
        df_weekly = pd.DataFrame(weekly_compute)
        df_weekly['startDate'] = pd.to_datetime(df_weekly['startDate'])
        df_weekly['Week'] = df_weekly['startDate'].dt.strftime('%Y-%m-%d')
        
        fig = px.line(
            df_weekly,
            x='Week',
            y='total',
            title="Weekly Compute Hours Trend",
            markers=True
        )
        fig = apply_chart_style(fig)
        fig.update_traces(line_color='#667eea', marker_color='#764ba2')
        fig.update_layout(height=400)
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Mining Rewards Chart
    if mining_rewards and isinstance(mining_rewards, list):
        st.subheader("⛏️ Monthly Mining Rewards")
        
        # Extract reward values from nested structure
        rewards_data = []
        for item in mining_rewards:
            if 'value' in item and 'monthFormat' in item:
                rewards_data.append({
                    'Month': item['monthFormat'],
                    'Reward': float(item['value'].get('reward', 0)),
                    'Commission': float(item['value'].get('rewardCommission', 0))
                })
        
        if rewards_data:
            df_mining = pd.DataFrame(rewards_data)
            
            fig = go.Figure()
            fig.add_trace(go.Bar(
                name='Rewards',
                x=df_mining['Month'],
                y=df_mining['Reward'],
                marker_color='#667eea'
            ))
            fig.add_trace(go.Bar(
                name='Commission',
                x=df_mining['Month'],
                y=df_mining['Commission'],
                marker_color='#f5576c'
            ))
            fig = apply_chart_style(fig, title="Monthly Mining Rewards")
            fig.update_layout(barmode='stack', height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Historical Revenue
    if historical_revenue and isinstance(historical_revenue, dict):
        st.subheader("💵 Historical Network Revenue")
        
        tabs = st.tabs(["📅 Daily", "📆 Weekly", "📊 Monthly"])
        
        # Daily Revenue
        with tabs[0]:
            if 'dailyRevenue' in historical_revenue:
                df_daily = pd.DataFrame(historical_revenue['dailyRevenue'])
                df_daily['date'] = pd.to_datetime(df_daily['date'])
                
                # Time range selector
                time_options = {
                    "Last 30 Days": 30,
                    "Last 90 Days": 90,
                    "Last 180 Days": 180,
                    "Last Year": 365,
                    "All Time": len(df_daily)
                }
                
                selected_range = st.selectbox(
                    "Select Time Range",
                    options=list(time_options.keys()),
                    index=4,  # Default to "All Time"
                    key="daily_range"
                )
                
                days_to_show = time_options[selected_range]
                df_filtered = df_daily.tail(days_to_show)
                
                fig = px.area(
                    df_filtered,
                    x='date',
                    y='usdValue',
                    title=f"Daily Revenue (USD) - {selected_range}",
                    labels={'date': 'Date', 'usdValue': 'USD Value'}
                )
                fig = apply_chart_style(fig)
                fig.update_traces(fill='tozeroy', line_color='#667eea', fillcolor='rgba(102, 126, 234, 0.3)')
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
                
                # Show summary stats
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Revenue", f"${format_number(df_filtered['usdValue'].sum())}")
                with col2:
                    st.metric("Average Daily", f"${format_number(df_filtered['usdValue'].mean())}")
                with col3:
                    st.metric("Peak Day", f"${format_number(df_filtered['usdValue'].max())}")
        
        # Weekly Revenue
        with tabs[1]:
            if 'weeklyRevenue' in historical_revenue:
                df_weekly_rev = pd.DataFrame(historical_revenue['weeklyRevenue'])
                df_weekly_rev['startDate'] = pd.to_datetime(df_weekly_rev['startDate'])
                df_weekly_rev['Week'] = df_weekly_rev['startDate'].dt.strftime('%Y-%m-%d')
                
                fig = px.bar(
                    df_weekly_rev,
                    x='Week',
                    y='usdValue',
                    title="Weekly Revenue (USD)",
                    labels={'Week': 'Week Starting', 'usdValue': 'USD Value'}
                )
                fig = apply_chart_style(fig)
                fig.update_traces(marker_color='#764ba2')
                fig.update_layout(height=400)
                fig.update_xaxes(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
        
        # Monthly Revenue
        with tabs[2]:
            if 'monthlyRevenue' in historical_revenue:
                df_monthly = pd.DataFrame(historical_revenue['monthlyRevenue'])
                df_monthly['Month'] = df_monthly.apply(lambda x: f"{int(x['year'])}-{int(x['month']):02d}", axis=1)
                
                fig = px.bar(
                    df_monthly,
                    x='Month',
                    y='usdValue',
                    title="Monthly Revenue (USD)",
                    labels={'Month': 'Month', 'usdValue': 'USD Value'}
                )
                fig = apply_chart_style(fig)
                fig.update_traces(marker_color='#4facfe')
                fig.update_layout(height=400)
                fig.update_xaxes(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Compute Purchases
    if compute_purchases:
        st.subheader("🛒 Compute Purchases")
        col1, col2 = st.columns([1, 2])
        
        with col1:
            if isinstance(compute_purchases, (int, float)):
                st.metric(
                    "Total Compute Purchases",
                    f"${format_number(compute_purchases)}"
                )


def show_raw_data():
    """Display raw data explorer."""
    
    st.header("🔍 Raw Data Explorer")
    
    # List all available JSON files
    json_files = list(DATA_DIR.glob("*.json"))
    
    if not json_files:
        st.warning("No data files found. Please run the scraper first.")
        return
    
    # File selector
    selected_file = st.selectbox(
        "Select a data file to explore",
        options=[f.stem for f in sorted(json_files)]
    )
    
    if selected_file:
        data = load_json_data(selected_file)
        
        if data:
            # Display info
            col1, col2, col3 = st.columns(3)
            
            with col1:
                data_type = type(data).__name__
                st.metric("Data Type", data_type)
            
            with col2:
                if isinstance(data, list):
                    st.metric("Items", len(data))
                elif isinstance(data, dict):
                    st.metric("Keys", len(data))
                else:
                    st.metric("Value", str(data)[:20])
            
            with col3:
                file_path = DATA_DIR / f"{selected_file}.json"
                file_size = file_path.stat().st_size
                st.metric("File Size", f"{file_size/1024:.2f} KB")
            
            st.divider()
            
            # Display options
            display_mode = st.radio(
                "Display Mode",
                ["📊 Table (if applicable)", "📝 JSON", "📥 Download"],
                horizontal=True
            )
            
            if display_mode == "📊 Table (if applicable)":
                if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
                    df = pd.DataFrame(data)
                    st.dataframe(df, use_container_width=True, hide_index=True)
                elif isinstance(data, dict):
                    # Check for nested structures
                    simple_items = {k: v for k, v in data.items() if not isinstance(v, (dict, list))}
                    if simple_items:
                        df = pd.DataFrame([{"Key": k, "Value": str(v)} for k, v in simple_items.items()])
                        st.dataframe(df, use_container_width=True, hide_index=True)
                    else:
                        st.json(data)
                else:
                    st.info(f"Value: {data}")
            
            elif display_mode == "📝 JSON":
                st.json(data)
            
            else:  # Download
                json_str = json.dumps(data, indent=2)
                st.download_button(
                    "📥 Download JSON",
                    data=json_str,
                    file_name=f"{selected_file}.json",
                    mime="application/json"
                )
                
                # Also offer CSV download for tabular data
                if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
                    df = pd.DataFrame(data)
                    csv_str = df.to_csv(index=False)
                    st.download_button(
                        "📥 Download CSV",
                        data=csv_str,
                        file_name=f"{selected_file}.csv",
                        mime="text/csv"
                    )


# Footer
def show_footer():
    st.divider()
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <p>Built with ❤️ using Streamlit | Data from <a href="https://aethir.com" style="color: #667eea;">Aethir Protocol</a></p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
    show_footer()

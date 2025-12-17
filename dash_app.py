#!/usr/bin/env python3
"""
Aethir Dashboard - Plotly Dash Version
Interactive data visualization for the Aethir decentralized GPU network.
"""

import dash
from dash import dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import json
from pathlib import Path

# Data directory
DATA_DIR = Path("data/raw")

# Color palette
COLORS = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe', '#43e97b', '#38f9d7']

# Initialize Dash app with Bootstrap theme
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.FONT_AWESOME],
    suppress_callback_exceptions=True,
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}]
)

app.title = "Aethir Dashboard"
server = app.server  # For deployment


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


def create_metric_card(title, value, icon, color="#667eea"):
    """Create a metric card component."""
    return dbc.Card([
        dbc.CardBody([
            html.Div([
                html.I(className=f"fas {icon} fa-2x", style={"color": color}),
            ], className="mb-2"),
            html.H6(title, className="text-muted mb-1", style={"fontSize": "0.85rem"}),
            html.H4(value, className="mb-0 fw-bold", style={"color": "#333"}),
        ], className="text-center py-3")
    ], className="h-100 shadow-sm", style={"borderTop": f"3px solid {color}"})


def apply_chart_layout(fig):
    """Apply consistent styling to charts."""
    fig.update_layout(
        paper_bgcolor='white',
        plot_bgcolor='#f8f9fa',
        font=dict(color='#333', family='Inter, -apple-system, sans-serif'),
        margin=dict(l=40, r=40, t=50, b=40),
        xaxis=dict(gridcolor='#e9ecef', linecolor='#dee2e6'),
        yaxis=dict(gridcolor='#e9ecef', linecolor='#dee2e6'),
        legend=dict(bgcolor='rgba(255,255,255,0.8)'),
    )
    return fig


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
weekly_compute = load_json_data("weekly-compute-hours")


# ============= NAVBAR =============
navbar = dbc.Navbar(
    dbc.Container([
        dbc.NavbarBrand([
            html.I(className="fas fa-globe me-2", style={"color": "#667eea"}),
            "Aethir Dashboard"
        ], className="fw-bold", style={"fontSize": "1.3rem", "color": "#333"}),
        dbc.Nav([
            dbc.NavItem(dbc.NavLink("Overview", href="/", active="exact", 
                style={"color": "#667eea", "fontWeight": "500", "padding": "0.5rem 1rem"})),
            dbc.NavItem(dbc.NavLink("Staking", href="/staking", active="exact",
                style={"color": "#667eea", "fontWeight": "500", "padding": "0.5rem 1rem"})),
            dbc.NavItem(dbc.NavLink("GPU Network", href="/gpu", active="exact",
                style={"color": "#667eea", "fontWeight": "500", "padding": "0.5rem 1rem"})),
            dbc.NavItem(dbc.NavLink("Historical", href="/historical", active="exact",
                style={"color": "#667eea", "fontWeight": "500", "padding": "0.5rem 1rem"})),
        ], navbar=True, className="ms-auto"),
    ], fluid=True),
    color="white",
    className="shadow-sm mb-4",
    style={"borderBottom": "3px solid #667eea", "padding": "0.75rem 0"}
)


# ============= OVERVIEW PAGE =============
def create_overview_page():
    # Staking data for pie chart
    staking_data = []
    if staked_ai:
        staking_data.append({"Category": "AI", "Staked": float(staked_ai.get("totalStaked", 0))})
    if staked_gaming:
        staking_data.append({"Category": "Gaming", "Staked": float(staked_gaming.get("totalStaked", 0))})
    if staked_idc:
        staking_data.append({"Category": "IDC", "Staked": float(staked_idc.get("totalStaked", 0))})
    if staked_edge:
        staking_data.append({"Category": "Edge", "Staked": float(staked_edge.get("totalStaked", 0))})
    
    df_staking = pd.DataFrame(staking_data) if staking_data else pd.DataFrame()
    
    # Checker nodes rewards
    rewards_data = []
    if checker_nodes and "rewardDistributed" in checker_nodes:
        rewards = checker_nodes["rewardDistributed"]
        rewards_data = [
            {"Category": "Base Rewards", "Amount": float(rewards.get("baseRewardTotal", 0))},
            {"Category": "Bonus Rewards", "Amount": float(rewards.get("bonusRewardTotal", 0))},
            {"Category": "Airdrop Rewards", "Amount": float(rewards.get("airdropRewardTotal", 0))},
        ]
    df_rewards = pd.DataFrame(rewards_data) if rewards_data else pd.DataFrame()
    
    return html.Div([
        # Header
        html.Div([
            html.H2("📊 Network Overview", className="mb-1"),
            html.P("Real-time metrics from the Aethir decentralized GPU network", className="text-muted"),
        ], className="mb-4"),
        
        # Top metrics
        dbc.Row([
            dbc.Col(create_metric_card("Total Network Revenue", f"${format_number(total_revenue)}", "fa-dollar-sign", "#667eea"), md=3),
            dbc.Col(create_metric_card("On-Chain Transactions", format_number(total_transactions, 0), "fa-link", "#764ba2"), md=3),
            dbc.Col(create_metric_card("Computed Hours", format_number(total_computed), "fa-bolt", "#f5576c"), md=3),
            dbc.Col(create_metric_card("Rendering Hours", format_number(total_rendering), "fa-paint-brush", "#4facfe"), md=3),
        ], className="mb-4 g-3"),
        
        # Daily overview
        dbc.Card([
            dbc.CardHeader(html.H5("🎯 Daily Overview", className="mb-0")),
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.H6("Settlement Date", className="text-muted"),
                        html.H4(overview.get("settleDate", "N/A") if overview else "N/A"),
                    ], md=3, className="text-center"),
                    dbc.Col([
                        html.H6("Daily Rewards", className="text-muted"),
                        html.H4(f"{format_number(float(overview.get('rewardTotal', 0)))} ATH" if overview else "N/A"),
                    ], md=3, className="text-center"),
                    dbc.Col([
                        html.H6("Active Devices", className="text-muted"),
                        html.H4(format_number(overview.get("validDeviceCount", 0), 0) if overview else "N/A"),
                    ], md=3, className="text-center"),
                    dbc.Col([
                        html.H6("Avg Reward/Device", className="text-muted"),
                        html.H4(f"{overview.get('avrRewardPerDevice', 'N/A')} ATH" if overview else "N/A"),
                    ], md=3, className="text-center"),
                ])
            ])
        ], className="mb-4 shadow-sm"),
        
        # Market info
        dbc.Card([
            dbc.CardHeader(html.H5("📈 Market Information", className="mb-0")),
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.H6("Market Cap", className="text-muted"),
                        html.H4(f"${format_number(overview_info.get('marketCap', 0))}" if overview_info else "N/A"),
                    ], md=3, className="text-center"),
                    dbc.Col([
                        html.H6("FDV", className="text-muted"),
                        html.H4(f"${format_number(overview_info.get('fdv', 0))}" if overview_info else "N/A"),
                    ], md=3, className="text-center"),
                    dbc.Col([
                        html.H6("24h Volume", className="text-muted"),
                        html.H4(f"${format_number(overview_info.get('volume24h', 0))}" if overview_info else "N/A"),
                    ], md=3, className="text-center"),
                    dbc.Col([
                        html.H6("Total Holders", className="text-muted"),
                        html.H4(format_number(overview_info.get('holdersTotal', 0), 0) if overview_info else "N/A"),
                    ], md=3, className="text-center"),
                ])
            ])
        ], className="mb-4 shadow-sm"),
        
        # Charts row
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Staking Distribution"),
                    dbc.CardBody([
                        dcc.Graph(
                            figure=apply_chart_layout(px.pie(
                                df_staking, values="Staked", names="Category",
                                color_discrete_sequence=COLORS,
                                hole=0.4
                            ).update_traces(textposition='inside', textinfo='percent+label')) if not df_staking.empty else go.Figure(),
                            config={"displayModeBar": False},
                            style={"height": "350px"}
                        )
                    ])
                ], className="shadow-sm h-100")
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Checker Node Rewards"),
                    dbc.CardBody([
                        dcc.Graph(
                            figure=apply_chart_layout(px.bar(
                                df_rewards, x="Category", y="Amount",
                                color="Category", color_discrete_sequence=COLORS
                            ).update_layout(showlegend=False)) if not df_rewards.empty else go.Figure(),
                            config={"displayModeBar": False},
                            style={"height": "350px"}
                        )
                    ])
                ], className="shadow-sm h-100")
            ], md=6),
        ], className="g-3"),
    ])


# ============= STAKING PAGE =============
def create_staking_page():
    # Staking data
    staking_data = []
    if staked_ai:
        staking_data.append({"Category": "AI Devices", "Staked": float(staked_ai.get("totalStaked", 0))})
    if staked_gaming:
        staking_data.append({"Category": "Gaming Devices", "Staked": float(staked_gaming.get("totalStaked", 0))})
    if staked_idc:
        staking_data.append({"Category": "IDC Devices", "Staked": float(staked_idc.get("totalStaked", 0))})
    if staked_edge:
        staking_data.append({"Category": "Edge Devices", "Staked": float(staked_edge.get("totalStaked", 0))})
    
    df_staking = pd.DataFrame(staking_data) if staking_data else pd.DataFrame()
    total_staked = df_staking["Staked"].sum() if not df_staking.empty else 0
    
    # Spec container data
    df_spec = pd.DataFrame(spec_container) if spec_container else pd.DataFrame()
    df_active = df_spec[(df_spec['stakeTotal'] > 0) | (df_spec['unstakeTotal'] > 0)] if not df_spec.empty else pd.DataFrame()
    top_staked = df_active.nlargest(10, 'stakeTotal') if not df_active.empty else pd.DataFrame()
    
    return html.Div([
        html.Div([
            html.H2("💰 Staking Analytics", className="mb-1"),
            html.P("Token staking metrics across device types", className="text-muted"),
        ], className="mb-4"),
        
        # Metrics
        dbc.Row([
            dbc.Col(create_metric_card("Total Staked", f"{format_number(total_staked)} ATH", "fa-lock", "#667eea"), md=3),
            dbc.Col(create_metric_card("AI APR", f"{staking_info.get('aiAPR', 0):.2f}%" if staking_info else "N/A", "fa-robot", "#764ba2"), md=3),
            dbc.Col(create_metric_card("Gaming APR", f"{staking_info.get('gamingAPR', 0):.2f}%" if staking_info else "N/A", "fa-gamepad", "#f5576c"), md=3),
            dbc.Col(create_metric_card("Total Rewards", f"{format_number(staking_info.get('totalReward', 0))} ATH" if staking_info else "N/A", "fa-trophy", "#4facfe"), md=3),
        ], className="mb-4 g-3"),
        
        # Charts
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Staking by Device Type"),
                    dbc.CardBody([
                        dcc.Graph(
                            figure=apply_chart_layout(px.pie(
                                df_staking, values="Staked", names="Category",
                                color_discrete_sequence=COLORS
                            ).update_traces(textposition='inside', textinfo='percent+label')) if not df_staking.empty else go.Figure(),
                            config={"displayModeBar": False},
                            style={"height": "400px"}
                        )
                    ])
                ], className="shadow-sm h-100")
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Total Staked by Category"),
                    dbc.CardBody([
                        dcc.Graph(
                            figure=apply_chart_layout(px.bar(
                                df_staking, x="Category", y="Staked",
                                color="Category", color_discrete_sequence=COLORS
                            ).update_layout(showlegend=False)) if not df_staking.empty else go.Figure(),
                            config={"displayModeBar": False},
                            style={"height": "400px"}
                        )
                    ])
                ], className="shadow-sm h-100")
            ], md=6),
        ], className="mb-4 g-3"),
        
        # Top specs
        dbc.Card([
            dbc.CardHeader("Top 10 Staked Specifications"),
            dbc.CardBody([
                dcc.Graph(
                    figure=apply_chart_layout(px.bar(
                        top_staked, x="specName", y="stakeTotal",
                        color="stakeTotal", color_continuous_scale="Viridis"
                    )) if not top_staked.empty else go.Figure(),
                    config={"displayModeBar": False},
                    style={"height": "400px"}
                )
            ])
        ], className="shadow-sm"),
    ])


# ============= GPU PAGE =============
def create_gpu_page():
    df_gpu = pd.DataFrame(gpu_info) if gpu_info else pd.DataFrame()
    
    if not df_gpu.empty:
        pool_stats = df_gpu.groupby('resourcePool').agg({
            'tflops': 'sum',
            'specName': 'count'
        }).reset_index()
        pool_stats.columns = ['Resource Pool', 'Total TFLOPS', 'GPU Count']
        
        top_gpus = df_gpu.nlargest(15, 'tflops')
    else:
        pool_stats = pd.DataFrame()
        top_gpus = pd.DataFrame()
    
    return html.Div([
        html.Div([
            html.H2("🖥️ GPU Network", className="mb-1"),
            html.P("GPU specifications and compute resources", className="text-muted"),
        ], className="mb-4"),
        
        # Metrics
        dbc.Row([
            dbc.Col(create_metric_card("GPU Types", str(len(df_gpu)) if not df_gpu.empty else "0", "fa-microchip", "#667eea"), md=3),
            dbc.Col(create_metric_card("Total TFLOPS", format_number(df_gpu['tflops'].sum()) if not df_gpu.empty else "0", "fa-bolt", "#764ba2"), md=3),
            dbc.Col(create_metric_card("Resource Pools", str(df_gpu['resourcePool'].nunique()) if not df_gpu.empty else "0", "fa-layer-group", "#f5576c"), md=3),
            dbc.Col(create_metric_card("Avg K Factor", f"{df_gpu['k'].astype(float).mean():.2f}" if not df_gpu.empty else "0", "fa-chart-line", "#4facfe"), md=3),
        ], className="mb-4 g-3"),
        
        # Charts
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("TFLOPS by Resource Pool"),
                    dbc.CardBody([
                        dcc.Graph(
                            figure=apply_chart_layout(px.pie(
                                pool_stats, values="Total TFLOPS", names="Resource Pool",
                                color_discrete_sequence=COLORS
                            ).update_traces(textposition='inside', textinfo='percent+label')) if not pool_stats.empty else go.Figure(),
                            config={"displayModeBar": False},
                            style={"height": "400px"}
                        )
                    ])
                ], className="shadow-sm h-100")
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("GPU Count by Pool"),
                    dbc.CardBody([
                        dcc.Graph(
                            figure=apply_chart_layout(px.bar(
                                pool_stats, x="Resource Pool", y="GPU Count",
                                color="Resource Pool", color_discrete_sequence=COLORS
                            ).update_layout(showlegend=False)) if not pool_stats.empty else go.Figure(),
                            config={"displayModeBar": False},
                            style={"height": "400px"}
                        )
                    ])
                ], className="shadow-sm h-100")
            ], md=6),
        ], className="mb-4 g-3"),
        
        # Top GPUs
        dbc.Card([
            dbc.CardHeader("Top 15 GPUs by TFLOPS"),
            dbc.CardBody([
                dcc.Graph(
                    figure=apply_chart_layout(px.bar(
                        top_gpus, x="specName", y="tflops",
                        color="resourcePool", color_discrete_sequence=COLORS
                    ).update_layout(xaxis_tickangle=45)) if not top_gpus.empty else go.Figure(),
                    config={"displayModeBar": False},
                    style={"height": "450px"}
                )
            ])
        ], className="shadow-sm"),
    ])


# ============= HISTORICAL PAGE =============
def create_historical_page():
    # Weekly compute
    df_weekly = pd.DataFrame(weekly_compute) if weekly_compute else pd.DataFrame()
    if not df_weekly.empty:
        df_weekly['startDate'] = pd.to_datetime(df_weekly['startDate'])
        df_weekly['Week'] = df_weekly['startDate'].dt.strftime('%Y-%m-%d')
    
    # Daily revenue
    df_daily = pd.DataFrame()
    if historical_revenue and 'dailyRevenue' in historical_revenue:
        df_daily = pd.DataFrame(historical_revenue['dailyRevenue'])
        df_daily['date'] = pd.to_datetime(df_daily['date'])
    
    # Monthly revenue
    df_monthly = pd.DataFrame()
    if historical_revenue and 'monthlyRevenue' in historical_revenue:
        df_monthly = pd.DataFrame(historical_revenue['monthlyRevenue'])
        df_monthly['Month'] = df_monthly.apply(lambda x: f"{int(x['year'])}-{int(x['month']):02d}", axis=1)
    
    # Mining rewards
    rewards_data = []
    if mining_rewards:
        for item in mining_rewards:
            if 'value' in item and 'monthFormat' in item:
                rewards_data.append({
                    'Month': item['monthFormat'],
                    'Reward': float(item['value'].get('reward', 0)),
                })
    df_mining = pd.DataFrame(rewards_data) if rewards_data else pd.DataFrame()
    
    return html.Div([
        html.Div([
            html.H2("📈 Historical Data", className="mb-1"),
            html.P("Historical trends and analytics", className="text-muted"),
        ], className="mb-4"),
        
        # Weekly compute
        dbc.Card([
            dbc.CardHeader("Weekly Compute Hours"),
            dbc.CardBody([
                dcc.Graph(
                    figure=apply_chart_layout(px.line(
                        df_weekly, x="Week", y="total",
                        markers=True
                    ).update_traces(line_color='#667eea', marker_color='#764ba2')) if not df_weekly.empty else go.Figure(),
                    config={"displayModeBar": False},
                    style={"height": "350px"}
                )
            ])
        ], className="mb-4 shadow-sm"),
        
        # Revenue section
        dbc.Card([
            dbc.CardHeader("Network Revenue"),
            dbc.CardBody([
                dbc.Tabs([
                    dbc.Tab([
                        html.Div([
                            html.Label("Select Time Range:", className="fw-bold mt-3"),
                            dcc.Dropdown(
                                id='daily-range',
                                options=[
                                    {'label': 'Last 30 Days', 'value': 30},
                                    {'label': 'Last 90 Days', 'value': 90},
                                    {'label': 'Last 180 Days', 'value': 180},
                                    {'label': 'Last Year', 'value': 365},
                                    {'label': 'All Time', 'value': 9999},
                                ],
                                value=9999,
                                className="mb-3",
                                style={"width": "200px"}
                            ),
                            dcc.Graph(id='daily-revenue-chart', config={"displayModeBar": False}, style={"height": "400px"})
                        ])
                    ], label="Daily", tab_id="daily"),
                    dbc.Tab([
                        dcc.Graph(
                            figure=apply_chart_layout(px.bar(
                                df_monthly, x="Month", y="usdValue",
                                labels={"usdValue": "USD Value"}
                            ).update_traces(marker_color='#4facfe').update_layout(xaxis_tickangle=45)) if not df_monthly.empty else go.Figure(),
                            config={"displayModeBar": False},
                            style={"height": "400px"}
                        )
                    ], label="Monthly", tab_id="monthly"),
                ], active_tab="daily")
            ])
        ], className="mb-4 shadow-sm"),
        
        # Mining rewards
        dbc.Card([
            dbc.CardHeader("Monthly Mining Rewards"),
            dbc.CardBody([
                dcc.Graph(
                    figure=apply_chart_layout(px.bar(
                        df_mining, x="Month", y="Reward",
                        color_discrete_sequence=['#667eea']
                    )) if not df_mining.empty else go.Figure(),
                    config={"displayModeBar": False},
                    style={"height": "350px"}
                )
            ])
        ], className="shadow-sm"),
        
        # Store daily data for callback
        dcc.Store(id='daily-data', data=df_daily.to_dict('records') if not df_daily.empty else [])
    ])


# Callback for daily revenue chart
@callback(
    Output('daily-revenue-chart', 'figure'),
    Input('daily-range', 'value'),
    Input('daily-data', 'data')
)
def update_daily_chart(days, data):
    if not data:
        return go.Figure()
    
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    
    if days != 9999:
        df = df.tail(days)
    
    fig = px.area(df, x='date', y='usdValue', labels={'date': 'Date', 'usdValue': 'USD Value'})
    fig.update_traces(fill='tozeroy', line_color='#667eea', fillcolor='rgba(102, 126, 234, 0.3)')
    return apply_chart_layout(fig)


# ============= APP LAYOUT =============
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    navbar,
    dbc.Container([
        html.Div(id='page-content')
    ], fluid=True, className="px-4 pb-4"),
    
    # Footer
    html.Footer([
        html.Hr(),
        html.P([
            "Built with ❤️ using Plotly Dash | Data from ",
            html.A("Aethir Protocol", href="https://aethir.com", target="_blank", style={"color": "#667eea"})
        ], className="text-center text-muted")
    ], className="mt-4")
], style={"backgroundColor": "#f8f9fa", "minHeight": "100vh"})


# Page routing callback
@callback(Output('page-content', 'children'), Input('url', 'pathname'))
def display_page(pathname):
    if pathname == '/staking':
        return create_staking_page()
    elif pathname == '/gpu':
        return create_gpu_page()
    elif pathname == '/historical':
        return create_historical_page()
    else:
        return create_overview_page()


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050)

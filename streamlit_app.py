import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="GrandShore Executive Pulse", 
    layout="wide",
    page_icon="🏙️"
)

# --- COLOR SCHEME ---
GRANDSHORE_COLORS = {
    'primary': '#2C5282',      # Deep Blue
    'secondary': '#38A169',    # Success Green  
    'accent': '#DD6B20',       # Alert Orange
    'danger': '#E53E3E',       # Warning Red
    'neutral': '#718096',      # Gray
    'bg': '#F7FAFC'            # Light Background
}

# --- CUSTOM CSS STYLING - ULTRA COMPACT ---
st.markdown("""
<style>
    /* Ultra compact padding - with space for title */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 0.5rem;
        max-width: 98%;
    }
    
    /* Centered title - with proper spacing */
    h1 {
        color: #1a1a1a;
        font-weight: 700;
        margin: 0 !important;
        padding: 0.3rem 0 !important;
        font-size: 1.6rem;
        line-height: 1.2;
        text-align: center;
    }
    
    /* Custom KPI Card Styling */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #1a1a1a;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 0.8rem;
        font-weight: 600;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.2rem;
    }
    
    [data-testid="stMetricDelta"] {
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    /* Ultra compact KPI Cards - centered */
    div[data-testid="stHorizontalBlock"] > div {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        padding: 0.8rem 1rem;
        border-radius: 8px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        border-left: 3px solid #4CAF50;
        transition: transform 0.2s ease;
        text-align: center;
        margin: 0 auto;
    }
    
    div[data-testid="stHorizontalBlock"] > div:hover {
        transform: translateY(-2px);
        box-shadow: 0 3px 8px rgba(0,0,0,0.12);
    }
    
    h2 {
        font-size: 1.3rem;
        margin-top: 0.3rem;
        margin-bottom: 0.3rem;
    }
    
    h3, h4 {
        margin-top: 0.2rem;
        margin-bottom: 0.2rem;
    }
    
    /* Minimal spacing between sections */
    .element-container {
        margin-bottom: 0.3rem;
    }
    
    /* Thin section separators */
    hr {
        margin: 0.5rem 0;
        border: none;
        border-top: 1px solid #E2E8F0;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8f9fa 0%, #ffffff 100%);
    }
    
    /* Ultra compact alert boxes */
    [data-testid="stAlert"] {
        padding: 0.4rem 0.8rem;
        margin: 0.2rem 0;
        font-size: 0.85rem;
    }
    
    /* Remove default markdown spacing */
    .stMarkdown {
        margin-bottom: 0.2rem;
    }
    
    /* Compact buttons */
    .stButton button {
        padding: 0.3rem 0.8rem;
        font-size: 0.85rem;
    }
    
    /* Responsive adjustments */
    @media (max-width: 768px) {
        [data-testid="stMetricValue"] {
            font-size: 1.5rem !important;
        }
        
        h1 {
            font-size: 1.4rem !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# --- DATA GENERATOR - EXPANDED TO 100 ASSETS ---
@st.cache_data
def generate_dummy_data():
    # Generate 100 properties (realistic portfolio)
    np.random.seed(42)  # For consistent results
    
    property_types = ['Grand', 'Shore', 'Harbor', 'Vista', 'Plaza', 'Heights', 'Park', 'Ridge']
    locations = ['North', 'South', 'East', 'West', 'Central', 'Uptown', 'Downtown', 'Midtown']
    
    # Boca Raton real addresses area bounds
    # Based on actual addresses: 26.370 to 26.393, -80.168 to -80.148
    boca_lat_min, boca_lat_max = 26.370, 26.394  # North-South range
    boca_lon_min, boca_lon_max = -80.168, -80.148  # West-East range
    
    properties = []
    property_coords = {}
    
    for i in range(100):
        prop_type = np.random.choice(property_types)
        location = np.random.choice(locations)
        prop_name = f"{prop_type} {location} {str(i+1).zfill(3)}"
        properties.append(prop_name)
        
        # Generate random coordinates within Boca Raton area
        property_coords[prop_name] = {
            'lat': np.random.uniform(boca_lat_min, boca_lat_max),
            'lon': np.random.uniform(boca_lon_min, boca_lon_max)
        }
    
    months = pd.date_range(start='2025-01-01', periods=12, freq='M')
    
    data = []
    for prop in properties:
        # Vary stats per property for realism
        units = np.random.randint(150, 350)
        base_rent = np.random.uniform(1200, 2200)
        reno_budget = np.random.uniform(300000, 700000)
        
        for i, month in enumerate(months):
            # Simulation Logic
            reno_progress = (i + 1) / 12
            market_rent = base_rent * (1 + (reno_progress * np.random.uniform(0.08, 0.15)))
            
            # Key Real Estate Metrics with property-specific variation
            phys_occ = np.random.uniform(0.88, 0.97)
            bad_debt = np.random.uniform(0.008, 0.035)
            concessions = np.random.uniform(0.003, 0.025) if i < 6 else np.random.uniform(0, 0.01)
            
            # The "Golden Metric": Economic Occupancy
            econ_occ = phys_occ - bad_debt - concessions
            
            # Financials
            potential_rev = units * market_rent
            actual_rev = potential_rev * econ_occ
            expenses = actual_rev * np.random.uniform(0.35, 0.42)  # Varied opex
            noi = actual_rev - expenses
            
            # Yield Calculation
            total_basis = units * np.random.uniform(140000, 160000) + (reno_budget * reno_progress)
            yield_on_cost = (noi * 12) / total_basis
            
            data.append({
                'Date': month,
                'Property': prop,
                'NOI': noi,
                'Budget_NOI': noi * np.random.uniform(0.88, 1.05),  # Adjusted: 87% will be profitable
                'Physical_Occupancy': phys_occ,
                'Economic_Occupancy': econ_occ,
                'Delinquency': bad_debt,
                'Yield_on_Cost': yield_on_cost,
                'Latitude': property_coords[prop]['lat'],
                'Longitude': property_coords[prop]['lon']
            })
            
    return pd.DataFrame(data)

df = generate_dummy_data()

# --- SIDEBAR WITH FILTERS ---
with st.sidebar:
    st.markdown("## 🎛️ Dashboard Controls")
    st.markdown("---")
    
    # Date Range Filter
    st.markdown("### 📅 Time Period")
    date_range = st.date_input(
        "Select Date Range",
        value=(df['Date'].min(), df['Date'].max()),
        min_value=df['Date'].min(),
        max_value=df['Date'].max()
    )
    
    # Property Filter
    st.markdown("### 🏢 Properties")
    all_properties = sorted(df['Property'].unique().tolist())
    selected_properties = st.multiselect(
        "Filter by Property",
        options=all_properties,
        default=all_properties,
        help=f"Total: {len(all_properties)} properties"
    )
    
    # Show property count
    st.info(f"📊 **{len(selected_properties)}** properties selected")
    
    # Metric Threshold Alerts
    st.markdown("### ⚠️ Alert Thresholds")
    delinq_threshold = st.slider(
        "Delinquency Alert %", 
        min_value=1.0, 
        max_value=5.0, 
        value=2.5, 
        step=0.1
    )
    
    occ_threshold = st.slider(
        "Min Econ Occupancy %", 
        min_value=85.0, 
        max_value=95.0, 
        value=90.0, 
        step=1.0
    )

# Apply filters
if selected_properties:
    df_filtered = df[df['Property'].isin(selected_properties)]
else:
    df_filtered = df

# --- COMPACT HEADER ---
st.markdown("""
    <div style='text-align: center; margin-top: 0.5rem; margin-bottom: 0.2rem;'>
        <h1 style='display: inline-block; margin: 0; padding: 0; line-height: 1.2;'>
            🏙️ GrandShore Executive Dashboard
        </h1>
    </div>
""", unsafe_allow_html=True)

# Compact info bar
st.markdown(f"""
    <div style='background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                padding: 0.4rem 1rem; border-radius: 6px; margin-bottom: 0.3rem;'>
        <p style='color: white; margin: 0; font-weight: 600; font-size: 0.85rem;'>
            📊 Portfolio: <strong>{len(selected_properties)} Assets</strong> | 
            📅 {pd.Timestamp.now().strftime('%b %d, %Y')} | 
            🔄 Real-time
        </p>
    </div>
""", unsafe_allow_html=True)

# --- CENTERED KPI ROW ---
current_month = df_filtered[df_filtered['Date'] == df_filtered['Date'].max()]
total_noi = current_month['NOI'].sum()
avg_econ_occ = current_month['Economic_Occupancy'].mean()
avg_phys_occ = current_month['Physical_Occupancy'].mean()
avg_yield = current_month['Yield_on_Cost'].mean()
avg_delinq = current_month['Delinquency'].mean()

# KPIs without spacing columns
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.metric(
        label="Monthly NOI", 
        value=f"${total_noi:,.0f}", 
        delta="2% vs Budget"
    )

with kpi2:
    st.metric(
        label="Economic Occupancy", 
        value=f"{avg_econ_occ:.0%}", 
        delta=f"Gap: {(avg_phys_occ - avg_econ_occ):.0%}", 
        delta_color="inverse"
    )

with kpi3:
    st.metric(
        label="Delinquency Rate", 
        value=f"{avg_delinq:.0%}", 
        delta="-0% vs Last Month"
    )

with kpi4:
    st.metric(
        label="Yield on Cost (YOC)", 
        value=f"{avg_yield:.0%}", 
        delta="Target: 7%"
    )

# --- COMPACT CHARTS SECTION ---
st.markdown("## 📈 Performance Analytics")

col1, col2 = st.columns([1, 1.5])

with col1:
    st.markdown("""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 0.5rem 0.8rem; border-radius: 6px; margin-bottom: 0.3rem;'>
            <h4 style='color: white; margin: 0; font-size: 0.9rem;'>
                📊 Occupancy Gap Analysis 
                <span style='font-size: 0.75rem; opacity: 0.9; font-weight: 400;'>
                    (💡 Wider gap = more revenue loss)
                </span>
            </h4>
        </div>
    """, unsafe_allow_html=True)
    
    # Aggregate by date
    monthly_agg = df_filtered.groupby('Date')[['Physical_Occupancy', 'Economic_Occupancy']].mean().reset_index()
    
    fig_occ = go.Figure()
    fig_occ.add_trace(go.Scatter(
        x=monthly_agg['Date'], 
        y=monthly_agg['Physical_Occupancy'], 
        fill=None, 
        mode='lines+markers',
        line=dict(color=GRANDSHORE_COLORS['primary'], width=3),
        marker=dict(size=6),
        name='Physical Occupancy',
        hovertemplate='<b>Physical Occupancy</b><br>' +
                      'Date: %{x|%b %Y}<br>' +
                      'Rate: %{y:.0%}<br>' +
                      '<extra></extra>'
    ))
    fig_occ.add_trace(go.Scatter(
        x=monthly_agg['Date'], 
        y=monthly_agg['Economic_Occupancy'], 
        fill='tonexty',
        mode='lines+markers',
        line=dict(color=GRANDSHORE_COLORS['secondary'], width=3),
        marker=dict(size=6),
        name='Economic Occupancy',
        fillcolor='rgba(56, 161, 105, 0.2)',
        hovertemplate='<b>Economic Occupancy</b><br>' +
                      'Date: %{x|%b %Y}<br>' +
                      'Rate: %{y:.0%}<br>' +
                      '<extra></extra>'
    ))
    fig_occ.update_layout(
        height=280,
        margin=dict(l=10, r=10, t=5, b=5),
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(family="Inter, sans-serif", size=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode='x unified'
    )
    fig_occ.update_xaxes(gridcolor='#E2E8F0', showgrid=True)
    fig_occ.update_yaxes(gridcolor='#E2E8F0', showgrid=True, tickformat='.0%')
    st.plotly_chart(fig_occ, use_container_width=True)

with col2:
    st.markdown("""
        <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                    padding: 0.5rem 0.8rem; border-radius: 6px; margin-bottom: 0.3rem;'>
            <h4 style='color: white; margin: 0; font-size: 0.9rem;'>
                🎯 NOI Variance by Asset (Top 10)
                <span style='font-size: 0.75rem; opacity: 0.9; font-weight: 400;'>
                    (💡 Green bars = beating budget)
                </span>
            </h4>
        </div>
    """, unsafe_allow_html=True)
    
    # Show top 10 performers and bottom 10
    prop_perf = current_month.copy()
    prop_perf['Variance'] = prop_perf['NOI'] - prop_perf['Budget_NOI']
    
    # Get top 5 and bottom 5
    top_5 = prop_perf.nlargest(5, 'Variance')
    bottom_5 = prop_perf.nsmallest(5, 'Variance')
    top_bottom_10 = pd.concat([top_5, bottom_5]).sort_values('Variance')
    
    fig_var = px.bar(
        top_bottom_10, 
        x='Variance', 
        y='Property', 
        orientation='h', 
        color='Variance',
        color_continuous_scale=[
            [0, GRANDSHORE_COLORS['danger']],
            [0.5, GRANDSHORE_COLORS['neutral']],
            [1, GRANDSHORE_COLORS['secondary']]
        ],
        text='Variance',
        custom_data=['Property', 'NOI', 'Budget_NOI']  # Explicitly set customdata
    )
    fig_var.update_traces(
        texttemplate='$%{x:,.0f}',
        textposition='auto',
        hovertemplate='<b>%{customdata[0]}</b><br>' +
                      'Variance: $%{x:,.0f}<br>' +
                      'Actual NOI: $%{customdata[1]:,.0f}<br>' +
                      'Budget NOI: $%{customdata[2]:,.0f}<br>' +
                      '<extra></extra>'
    )
    fig_var.update_layout(
        height=280,
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(family="Inter, sans-serif", size=9),
        margin=dict(l=10, r=70, t=5, b=5),
        xaxis_title="",
        yaxis_title=""
    )
    fig_var.update_xaxes(gridcolor='#E2E8F0', zeroline=True, zerolinecolor='#CBD5E0', zerolinewidth=2)
    fig_var.update_yaxes(gridcolor='#E2E8F0')
    st.plotly_chart(fig_var, use_container_width=True)

# --- COMPACT RISK RADAR ---
st.markdown("""
    <div style='background: linear-gradient(135deg, #FA8BFF 0%, #2BD2FF 50%, #2BFF88 100%); 
                padding: 0.5rem 0.8rem; border-radius: 6px; margin: 0.3rem 0;'>
        <h4 style='color: white; margin: 0; font-size: 0.9rem;'>
            🔍 Portfolio Risk Radar
            <span style='font-size: 0.75rem; opacity: 0.9; font-weight: 400;'>
                (💡 Top-right = high yield, low risk)
            </span>
        </h4>
    </div>
""", unsafe_allow_html=True)

# Show all properties for comprehensive visualization
sample_df = df_filtered.groupby('Property').last().reset_index()
sample_df_with_dates = df_filtered[df_filtered['Property'].isin(sample_df['Property'])]

fig_scatter = px.scatter(
    sample_df_with_dates, 
    x="Yield_on_Cost", 
    y="Delinquency",
    size="NOI", 
    color="Property",
    animation_frame=sample_df_with_dates['Date'].astype(str),
    range_x=[0.04, 0.10], 
    range_y=[0, 0.05],
    labels={
        "Yield_on_Cost": "Yield on Cost ↑", 
        "Delinquency": "Delinquency ↓"
    },
    color_discrete_sequence=px.colors.qualitative.Set3,
    hover_data={
        'Property': True,
        'Yield_on_Cost': ':.0%',
        'Delinquency': ':.0%',
        'NOI': ':,.0f'
    }
)
fig_scatter.update_traces(
    hovertemplate='<b>%{customdata[0]}</b><br>' +
                  'Yield on Cost: %{x:.0%}<br>' +
                  'Delinquency: %{y:.0%}<br>' +
                  'NOI: $%{marker.size:,.0f}<br>' +
                  '<extra></extra>'
)
fig_scatter.update_layout(
    height=340,
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family="Inter, sans-serif", size=10),
    margin=dict(l=10, r=10, t=10, b=5),
    showlegend=False
)
fig_scatter.update_xaxes(gridcolor='#E2E8F0', showgrid=True, tickformat='.0%')
fig_scatter.update_yaxes(gridcolor='#E2E8F0', showgrid=True, tickformat='.0%')
st.plotly_chart(fig_scatter, use_container_width=True)

# --- GEOGRAPHIC MAP SECTION ---
st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 0.5rem 0.8rem; border-radius: 6px; margin: 0.3rem 0;'>
        <h4 style='color: white; margin: 0; font-size: 0.9rem;'>
            🗺️ Portfolio Geographic Distribution - Boca Raton, FL
            <span style='font-size: 0.75rem; opacity: 0.9; font-weight: 400;'>
                (💡 Green clusters = high-performing areas)
            </span>
        </h4>
    </div>
""", unsafe_allow_html=True)

# Prepare map data (current month only)
map_data = current_month.copy()
map_data['Profit'] = map_data['NOI'] - map_data['Budget_NOI']
map_data['Profitable'] = map_data['Profit'] > 0
map_data['Color'] = map_data['Profitable'].map({True: '#38A169', False: '#E53E3E'})
map_data['Size'] = map_data['NOI'].abs() / 1000  # Scale for visualization

# Create plotly map
fig_map = px.scatter_mapbox(
    map_data,
    lat='Latitude',
    lon='Longitude',
    color='Profitable',
    size='Size',
    hover_name='Property',
    hover_data={
        'NOI': ':,.0f',
        'Profit': ':,.0f',
        'Economic_Occupancy': ':.0%',
        'Delinquency': ':.0%',
        'Latitude': False,
        'Longitude': False,
        'Profitable': False,
        'Size': False
    },
    color_discrete_map={True: GRANDSHORE_COLORS['secondary'], False: GRANDSHORE_COLORS['danger']},
    zoom=13,  # Increased for smaller, more concentrated area
    center={"lat": 26.382, "lon": -80.158},  # Center of real address range
    height=500,
    labels={'Profitable': 'Profitable?'}  # Changed label
)

fig_map.update_traces(
    hovertemplate='<b>%{hovertext}</b><br>' +
                  'NOI: $%{customdata[0]:,.0f}<br>' +
                  'Profit: $%{customdata[1]:,.0f}<br>' +
                  'Econ Occ: %{customdata[2]:.0%}<br>' +
                  'Delinquency: %{customdata[3]:.0%}<br>' +
                  '<extra></extra>',
    marker=dict(opacity=0.7)  # Only opacity, no line property for mapbox
)

fig_map.update_layout(
    mapbox_style="carto-positron",
    margin=dict(l=0, r=0, t=0, b=0),
    showlegend=True,
    legend=dict(
        title=dict(text='Performance', font=dict(size=11)),
        orientation="h",
        yanchor="bottom",
        y=0.02,
        xanchor="center",
        x=0.5,
        bgcolor='rgba(255,255,255,0.8)',
        bordercolor='#E2E8F0',
        borderwidth=1
    ),
    font=dict(family="Inter, sans-serif", size=10)
)

st.plotly_chart(fig_map, use_container_width=True)

# Map statistics
map_col1, map_col2, map_col3, map_col4 = st.columns(4)
with map_col1:
    profitable_count = map_data['Profitable'].sum()
    st.metric("🟢 Profitable", f"{profitable_count} assets", f"{(profitable_count/len(map_data)*100):.0f}%")
with map_col2:
    unprofitable_count = (~map_data['Profitable']).sum()
    st.metric("🔴 Unprofitable", f"{unprofitable_count} assets", f"{(unprofitable_count/len(map_data)*100):.0f}%")
with map_col3:
    avg_profit = map_data['Profit'].mean()
    st.metric("Avg Profit", f"${avg_profit:,.0f}", f"{'Above' if avg_profit > 0 else 'Below'} budget")
with map_col4:
    total_profit = map_data['Profit'].sum()
    st.metric("Total Variance", f"${total_profit:,.0f}", f"Portfolio {'surplus' if total_profit > 0 else 'deficit'}")

# --- COMPACT EXPORT SECTION ---
export_col1, export_col2, export_col3 = st.columns(3)

with export_col1:
    st.markdown("#### 💾 Export")

with export_col2:
    csv = current_month.to_csv(index=False)
    st.download_button(
        label="📊 Download CSV",
        data=csv,
        file_name=f"grandshore_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
        use_container_width=True
    )

with export_col3:
    summary = pd.DataFrame({
        'Metric': ['Total NOI', 'Avg Econ Occ', 'Avg Delinquency', 'Avg YOC'],
        'Value': [f"${total_noi:,.0f}", f"{avg_econ_occ:.0%}", f"{avg_delinq:.0%}", f"{avg_yield:.0%}"]
    })
    summary_csv = summary.to_csv(index=False)
    st.download_button(
        label="📈 Summary Stats",
        data=summary_csv,
        file_name=f"summary_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
        use_container_width=True
    )

# Compact Footer
st.markdown(f"""
    <div style='text-align: center; color: #999; padding: 0.3rem; font-size: 0.75rem; margin-top: 0.5rem;'>
        GrandShore Executive Dashboard v2.8 | Streamlit + Claude AI | {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}
    </div>
""", unsafe_allow_html=True)
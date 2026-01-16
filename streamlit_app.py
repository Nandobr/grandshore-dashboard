import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="GrandShore Asset Manager", layout="wide")

# --- 1. DATA GENERATOR ---
@st.cache_data
def generate_dummy_data():
    # Create 100 Unique Property Names
    properties = [f"GrandShore Asset {i+1:03d}" for i in range(100)] # Changed 100 to 100
    months = pd.date_range(start='2025-01-01', periods=12, freq='ME')
    data = []
    
    for prop in properties:
        # Randomized Property Profiles
        units = np.random.choice([150, 200, 250, 300])
        base_rent = np.random.uniform(1300, 1900)
        reno_budget = 500000
        start_phys_occ = np.random.uniform(0.90, 0.98)
        
        for i, month in enumerate(months):
            # Simulation Logic
            reno_progress = (i + 1) / 12
            market_rent = base_rent * (1 + (reno_progress * 0.12)) 
            
            # Occupancy Drag (Random hits to occupancy during renovation)
            phys_occ = start_phys_occ - (np.random.uniform(0, 0.03) if i in [4, 5, 6] else 0) 
            
            # Bad Debt & Concessions
            bad_debt = np.random.uniform(0.01, 0.03) 
            concessions = np.random.uniform(0.005, 0.02) if i < 6 else 0.002
            
            # Calculated Metrics
            econ_occ = phys_occ - bad_debt - concessions
            potential_rev = units * market_rent
            actual_rev = potential_rev * econ_occ
            noi = actual_rev * 0.62 # 62% Margin
            
            # Yield: Annualized NOI / (Purchase Price + Reno Spend)
            total_basis = (units * 155000) + (reno_budget * reno_progress)
            yield_on_cost = (noi * 12) / total_basis
            
            data.append({
                'Date': month,
                'Date_Str': month.strftime("%Y-%m"),
                'Property': prop,
                'Units': units,
                'NOI': noi,
                'Budget_NOI': noi * np.random.uniform(0.85, 1.15), # Simulated Variance
                'Physical_Occupancy': phys_occ,
                'Economic_Occupancy': econ_occ,
                'Delinquency': bad_debt,
                'Yield_on_Cost': yield_on_cost
            })
    return pd.DataFrame(data)

# Load Data
df = generate_dummy_data()

# --- 2. SIDEBAR FILTER ---
st.sidebar.header("Explore Portfolio")
# Selectbox to choose a specific property
selected_prop = st.sidebar.selectbox("Select a Property to Deep-Dive:", df['Property'].unique())

# --- 3. DASHBOARD LAYOUT ---
st.title("🏙️ GrandShore Executive Pulse")
st.markdown(f"**Portfolio View: {len(df['Property'].unique())} Assets**")

# TOP ROW: PORTFOLIO KPIs
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

# Filter for the latest month only for KPIs and Risk Radar
latest_month = df[df['Date'] == df['Date'].max()]

kpi1.metric("Portfolio NOI", f"${latest_month['NOI'].sum():,.0f}", "2.1% vs Budget")
kpi2.metric("Avg Econ Occupancy", f"{latest_month['Economic_Occupancy'].mean():.1%}", "-0.4%")
kpi3.metric("Avg Delinquency", f"{latest_month['Delinquency'].mean():.1%}", "-0.1%", delta_color="inverse")
kpi4.metric("Avg Yield on Cost", f"{latest_month['Yield_on_Cost'].mean():.2%}", "Target: 6.5%")

st.markdown("---")

# MIDDLE ROW: OUTLIER ANALYSIS & RISK RADAR
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Top/Bottom 10 Assets (NOI Variance)")
    prop_perf = latest_month.copy()
    prop_perf['Variance'] = prop_perf['NOI'] - prop_perf['Budget_NOI']
    prop_perf_sorted = prop_perf.sort_values('Variance')
    outliers = pd.concat([prop_perf_sorted.head(10), prop_perf_sorted.tail(10)])
    outliers = outliers.sort_values('Variance')

    fig_var = px.bar(outliers, x='Variance', y='Property', orientation='h', 
                     color='Variance', color_continuous_scale='RdYlGn', text_auto='.2s')
    fig_var.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig_var)

with col2:
    st.subheader("Portfolio Risk Radar")
    fig_scatter = px.scatter(latest_month, x="Yield_on_Cost", y="Delinquency", 
                             size="NOI", color="Yield_on_Cost", 
                             hover_name="Property", 
                             color_continuous_scale='Viridis',
                             labels={"Yield_on_Cost": "Yield on Cost (High is Good)", "Delinquency": "Delinquency (Low is Good)"})
    fig_scatter.update_layout(height=400)
    st.plotly_chart(fig_scatter)
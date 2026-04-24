import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os

# Set page config for a premium look
st.set_page_config(
    page_title="COVID-19 Global Tracker",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for premium aesthetics
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stMetric {
        background-color: #1e2130;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    h1, h2, h3 {
        color: #00d4ff;
    }
    </style>
    """, unsafe_allow_html=True)

@st.cache_data
def load_data():
    local_path = "owid-covid-data.csv"
    urls = [
        "https://covid.ourworldindata.org/data/owid-covid-data.csv",
        "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/owid-covid-data.csv" # Archive mirror
    ]
    
    # Check if local file exists first
    if os.path.exists(local_path):
        try:
            df = pd.read_csv(local_path)
            df['date'] = pd.to_datetime(df['date'])
            return df, "Loaded from local file."
        except Exception as e:
            st.warning(f"Failed to read local file: {e}")

    # Try URLs
    for url in urls:
        try:
            df = pd.read_csv(url)
            df['date'] = pd.to_datetime(df['date'])
            # Save locally for future offline use
            df.to_csv(local_path, index=False)
            return df, f"Downloaded latest data from {url.split('/')[2]}."
        except Exception as e:
            continue
            
    return None, "Unable to connect to data sources. Please check your internet connection or provide a local 'owid-covid-data.csv' file."

def main():
    st.title("🌍 COVID-19 Global EDA Dashboard")
    st.markdown("---")

    with st.spinner("Fetching data..."):
        df, status_msg = load_data()
        
    if df is None:
        st.error(status_msg)
        st.info("💡 **Tip**: You can download the dataset manually from [Our World in Data](https://covid.ourworldindata.org/data/owid-covid-data.csv) and place it in the project folder as `owid-covid-data.csv`.")
        return
    else:
        st.sidebar.success(status_msg)

    # Sidebar Controls
    st.sidebar.header("Navigation & Filters")
    
    countries = sorted(df['location'].unique())
    default_countries = ['United States', 'United Kingdom', 'India', 'Brazil', 'Germany']
    selected_countries = st.sidebar.multiselect(
        "Select Countries to Compare", 
        options=countries, 
        default=[c for c in default_countries if c in countries]
    )

    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(df['date'].min(), df['date'].max()),
        min_value=df['date'].min(),
        max_value=df['date'].max()
    )

    rolling_avg = st.sidebar.slider("7-Day Rolling Average Smoothing", 1, 14, 7)

    if not selected_countries:
        st.warning("Please select at least one country to view data.")
        return

    # Filter Data
    mask = (df['location'].isin(selected_countries)) & \
           (df['date'] >= pd.Timestamp(date_range[0])) & \
           (df['date'] <= pd.Timestamp(date_range[1]))
    filtered_df = df[mask].copy()

    # Handle missing values for key metrics
    fill_cols = ['new_cases', 'new_deaths', 'total_cases', 'total_deaths', 'people_vaccinated']
    filtered_df[fill_cols] = filtered_df[fill_cols].fillna(0)

    # Calculations
    # Death Rate per 100k: (total_deaths / population) * 100,000
    # Vaccination Rate per 100k: (people_vaccinated / population) * 100,000
    filtered_df['death_rate_100k'] = (filtered_df['new_deaths'] / filtered_df['population']) * 100000
    filtered_df['vax_rate_100k'] = (filtered_df['people_vaccinated'] / filtered_df['population']) * 100000

    # Layout: Top Metrics
    st.subheader("📊 Key Metrics (Latest Data)")
    cols = st.columns(len(selected_countries))
    for i, country in enumerate(selected_countries):
        country_latest = filtered_df[filtered_df['location'] == country].sort_values('date').iloc[-1]
        
        # Safe conversion handling NaNs
        total_cases = int(country_latest['total_cases']) if pd.notnull(country_latest['total_cases']) else 0
        new_cases = int(country_latest['new_cases']) if pd.notnull(country_latest['new_cases']) else 0
        
        with cols[i]:
            st.metric(
                label=country,
                value=f"{total_cases:,}",
                delta=f"{new_cases:,} New Cases"
            )

    st.markdown("---")

    # Layout: Charts
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Case Trends (New Cases)")
        fig_cases = px.line(
            filtered_df, 
            x='date', 
            y='new_cases', 
            color='location',
            template="plotly_dark",
            title=f"New Daily Cases"
        )
        # Add rolling average
        for country in selected_countries:
            country_df = filtered_df[filtered_df['location'] == country].sort_values('date')
            rolling = country_df['new_cases'].rolling(window=rolling_avg).mean()
            fig_cases.add_trace(go.Scatter(
                x=country_df['date'], 
                y=rolling, 
                name=f"{country} ({rolling_avg}d Avg)",
                line=dict(dash='dash', width=2),
                opacity=0.7
            ))
        
        # Add event markers
        events = [
            ("2020-03-11", "Pandemic Declared"),
            ("2020-12-14", "US Vax Rollout"),
            ("2021-11-26", "Omicron Detected")
        ]
        for edate, etext in events:
            fig_cases.add_vline(x=edate, line_width=1, line_dash="dot", line_color="orange")
            fig_cases.add_annotation(x=edate, y=1, text=etext, showarrow=False, yref="paper", textangle=-90)
            
        st.plotly_chart(fig_cases, use_container_width=True)

    with col2:
        st.subheader("💀 Death Rates per 100k")
        # Calculate daily death rate per 100k and smooth it
        filtered_df['death_rate_100k_smoothed'] = filtered_df.groupby('location')['death_rate_100k'].transform(lambda x: x.rolling(window=rolling_avg).mean())
        
        fig_deaths = px.line(
            filtered_df, 
            x='date', 
            y='death_rate_100k_smoothed', 
            color='location',
            template="plotly_dark",
            title=f"New Deaths per 100,000 (Smoothed)"
        )
        st.plotly_chart(fig_deaths, use_container_width=True)

    # Secondary Charts Row
    col3, col4 = st.columns(2)
    
    with col3:
        st.subheader("💉 Vaccination Coverage")
        fig_vax = px.line(
            filtered_df, 
            x='date', 
            y='people_vaccinated_per_hundred', 
            color='location',
            template="plotly_dark",
            title="People Vaccinated (%)"
        )
        st.plotly_chart(fig_vax, use_container_width=True)
        
    with col4:
        st.subheader("📊 Comparison: Mortality vs Vaccination")
        latest_data = filtered_df.groupby('location').tail(1)
        fig_scatter = px.scatter(
            latest_data,
            x='people_vaccinated_per_hundred',
            y='total_deaths_per_million',
            size='population',
            color='location',
            hover_name='location',
            template="plotly_dark",
            title="Total Deaths vs Vax Rate (Bubble size = Population)"
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    # Annotations & Events
    st.markdown("### 📌 Key Event Timeline")
    # Example annotations (hardcoded for demonstration as per instructions)
    events = [
        {"date": "2020-03-11", "event": "WHO declares COVID-19 a pandemic"},
        {"date": "2020-12-08", "event": "First COVID-19 vaccine administered (UK)"},
        {"date": "2021-04-01", "event": "Delta variant surge begins globally"},
        {"date": "2021-11-26", "event": "Omicron variant classified as VOC"}
    ]
    
    for event in events:
        st.info(f"**{event['date']}**: {event['event']}")

    # Summary Section
    st.markdown("---")
    st.subheader("📝 Insights & Summary")
    st.write("""
    The visualization above highlights the distinct waves of the pandemic across different regions. 
    Key observations:
    - **Smoothing**: The 7-day rolling average helps filter out weekend reporting noise.
    - **Vaccination**: Countries with higher vaccine coverage often show decoupled trends between cases and deaths.
    - **Variants**: Major spikes often correlate with the emergence of new variants (Alpha, Delta, Omicron).
    """)

if __name__ == "__main__":
    main()

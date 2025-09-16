import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
from typing import List, Dict

# Page configuration
st.set_page_config(
    page_title="Global Livability Radar",
    page_icon="🌍",
    layout="wide"
)

@st.cache_data
def load_data():
    """Load and prepare the livability data"""
    try:
        df = pd.read_csv('global-livability-radar-data.csv')
        # Remove any empty rows
        df = df.dropna(subset=['Country'])
        return df
    except FileNotFoundError:
        st.error("Data file not found. Please ensure 'global-livability-radar-data.csv' is in the current directory.")
        return None
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None

def normalize_data(df: pd.DataFrame, metrics: List[str]) -> pd.DataFrame:
    """Normalize metrics to 0-100 scale"""
    df_normalized = df.copy()
    
    for metric in metrics:
        if metric in df.columns:
            # Get min and max values for the metric
            min_val = df[metric].min()
            max_val = df[metric].max()
            
            # Special handling for metrics where lower is better (GINI_Index, AQI, Cost_of_Living_Index)
            if metric in ['GINI_Index', 'AQI', 'Cost_of_Living_Index']:
                # Invert the scale for these metrics
                df_normalized[metric] = 100 - ((df[metric] - min_val) / (max_val - min_val) * 100)
            else:
                # Normal scaling for metrics where higher is better
                df_normalized[metric] = (df[metric] - min_val) / (max_val - min_val) * 100
    
    return df_normalized

def create_radar_chart(country_data: pd.Series, metrics: List[str], country_name: str) -> go.Figure:
    """Create a radar chart for a single country"""
    
    # Prepare data for radar chart
    values = []
    labels = []
    
    for metric in metrics:
        if metric in country_data.index:
            values.append(country_data[metric])
            # Clean up metric names for display
            label = metric.replace('_', ' ').replace('Pct', '%').title()
            if 'Ppp' in label:
                label = label.replace('Ppp', 'PPP')
            if 'Gdp' in label:
                label = label.replace('Gdp', 'GDP')
            if 'Aqi' in label:
                label = label.replace('Aqi', 'AQI')
            labels.append(label)
    
    # Close the radar chart by repeating the first value
    values += values[:1]
    labels += labels[:1]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=labels,
        fill='toself',
        name=country_name,
        line=dict(width=2),
        opacity=0.7
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickvals=[0, 25, 50, 75, 100],
                ticktext=['0', '25', '50', '75', '100']
            )
        ),
        showlegend=False,
        title=dict(
            text=country_name,
            x=0.5,
            font=dict(size=16, color="black")
        ),
        height=400,
        margin=dict(t=60, b=40, l=40, r=40)
    )
    
    return fig

def main():
    # Load data
    df = load_data()
    if df is None:
        return
    
    # Sidebar
    st.sidebar.title("🌍 Global Livability Radar")
    st.sidebar.markdown("*Compare the world's most livable countries*")
    st.sidebar.markdown("---")
    
    # Country selector
    st.sidebar.subheader("Select Countries")
    available_countries = sorted(df['Country'].tolist())
    selected_countries = st.sidebar.multiselect(
        "Choose up to 5 countries to compare:",
        available_countries,
        default=[],
        max_selections=5,
        help="Select 1-5 countries for comparison"
    )
    
    if len(selected_countries) > 5:
        st.sidebar.warning("Please select no more than 5 countries for optimal comparison.")
        selected_countries = selected_countries[:5]
    
    # Metric selector
    st.sidebar.subheader("Select Metrics")
    available_metrics = [col for col in df.columns if col != 'Country']
    
    # Default metrics selection
    default_metrics = [
        'GDP_per_Capita_PPP', 
        'Life_Expectancy', 
        'Safety_Index', 
        'Healthcare_Index',
        'Clean_Water_Access_Pct',
        'Internet_Speed_Mbps',
        'AQI'
    ]
    
    # Filter default metrics to only include those actually in the dataset
    default_metrics = [metric for metric in default_metrics if metric in available_metrics]
    
    selected_metrics = st.sidebar.multiselect(
        "Choose metrics for comparison:",
        available_metrics,
        default=default_metrics,
        help="Select the metrics to display on the radar charts"
    )
    
    # Main panel
    st.title("🌍 Global Livability Radar")
    st.markdown("### Compare countries across multiple livability metrics")
    
    if not selected_countries:
        st.info("👈 Please select one or more countries from the sidebar to begin.")
        
        # Show available metrics information
        st.subheader("Available Metrics")
        metric_descriptions = {
            'GDP_per_Capita_PPP': 'GDP per Capita (PPP) - Economic prosperity indicator',
            'GINI_Index': 'GINI Index - Income inequality (lower is better)',
            'AQI': 'Air Quality Index - Air pollution level (lower is better)',
            'Clean_Water_Access_Pct': 'Clean Water Access % - Population with clean water access',
            'Life_Expectancy': 'Life Expectancy - Average years of life',
            'Healthcare_Index': 'Healthcare Index - Quality of healthcare system',
            'Safety_Index': 'Safety Index - Overall safety and security',
            'Internet_Speed_Mbps': 'Internet Speed (Mbps) - Average internet connection speed',
            'Cost_of_Living_Index': 'Cost of Living Index - Relative cost of living (lower is better)'
        }
        
        for metric, description in metric_descriptions.items():
            if metric in available_metrics:
                st.write(f"**{metric.replace('_', ' ').title()}**: {description}")
        
        return
    
    if not selected_metrics:
        st.warning("Please select at least one metric to display the charts.")
        return
    
    # Normalize data
    df_normalized = normalize_data(df, selected_metrics)
    
    # Filter data for selected countries
    country_data = df_normalized[df_normalized['Country'].isin(selected_countries)].set_index('Country')
    
    # Create columns for side-by-side charts
    cols = st.columns(len(selected_countries))
    
    # Generate radar charts
    for i, country in enumerate(selected_countries):
        with cols[i]:
            if country in country_data.index:
                fig = create_radar_chart(country_data.loc[country], selected_metrics, country)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.error(f"Data not found for {country}")
    
    # Data table display
    with st.expander("📊 View Raw & Normalized Data"):
        st.subheader("Raw Data")
        raw_data = df[df['Country'].isin(selected_countries)][['Country'] + selected_metrics]
        st.dataframe(raw_data.set_index('Country'), use_container_width=True)
        
        st.subheader("Normalized Data (0-100 Scale)")
        normalized_display = df_normalized[df_normalized['Country'].isin(selected_countries)][['Country'] + selected_metrics]
        # Round normalized values for better display
        for metric in selected_metrics:
            normalized_display[metric] = normalized_display[metric].round(1)
        st.dataframe(normalized_display.set_index('Country'), use_container_width=True)
        
        st.markdown("""
        **Note**: 
        - All metrics are normalized to a 0-100 scale for fair comparison
        - For GINI Index, AQI, and Cost of Living Index, lower original values are better, so they are inverted in the normalization
        - Higher normalized scores (closer to 100) always indicate better livability conditions
        """)

if __name__ == "__main__":
    main()

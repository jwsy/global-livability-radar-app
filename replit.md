# Global Livability Radar

## Overview

Global Livability Radar is an interactive web application built with Streamlit that enables users to compare the livability of different countries through side-by-side radar chart visualizations. The application allows users to select up to five countries and customize which livability metrics to display, providing an intuitive way to analyze and compare country-level statistics such as GDP, life expectancy, safety indices, and other quality-of-life indicators.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit-based single-page application with wide layout configuration
- **Layout Pattern**: Sidebar for controls and main panel for visualizations
- **Component Structure**: 
  - Sidebar contains country selector (multi-select, max 5 countries) and metric selector
  - Main panel displays conditional content with dynamic column layout based on selected countries
  - Each country gets its own column with header and radar chart

### Data Processing Architecture
- **Data Loading**: CSV-based data source with caching using `@st.cache_data` decorator
- **Normalization Strategy**: Min-max scaling to 0-100 range with special handling for inverse metrics
- **Inverse Metrics**: GINI Index, Air Quality Index (AQI), and Cost of Living Index are inverted since lower values indicate better livability

### Visualization Architecture
- **Chart Library**: Plotly Graph Objects for interactive radar charts
- **Chart Design**: Individual radar charts per country enabling side-by-side comparison
- **Responsive Layout**: Dynamic column generation based on number of selected countries

### Error Handling
- File not found handling for missing CSV data
- General exception handling for data loading errors
- User input validation (country selection limits)

## External Dependencies

### Core Libraries
- **Streamlit**: Web application framework for the user interface
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive visualization library (specifically plotly.graph_objects)
- **NumPy**: Numerical computing support

### Data Source
- **CSV File**: `global-livability-radar-data.csv` containing country-level livability statistics
- **Expected Metrics**: GDP, Life Expectancy, Safety Index, GINI Index, AQI, Cost of Living Index, and other livability indicators

### Future Integration Possibilities
- World Bank API for real-time data
- OECD API for economic indicators
- Numbeo API for cost of living data
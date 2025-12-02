import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
from statsmodels.tsa.seasonal import seasonal_decompose
from prophet import Prophet
from prophet.plot import plot_plotly
from prophet.diagnostics import cross_validation, performance_metrics

# Theme configuration - Dark theme only
theme_config = {
    'bg_color': '#0E1117',
    'text_color': '#FAFAFA',
    'grid_color': '#2A2D3D',
    'plot_bgcolor': 'rgba(0,0,0,0)',
    'paper_bgcolor': 'rgba(0,0,0,0)',
    'card_bgcolor': '#1E2130',
    'primary_color': '#1F77B4',
    'secondary_color': '#FF7F0E',
    'font_family': 'Arial, sans-serif'
}

# Set page config
st.set_page_config(
    page_title="Passenger Traffic Analysis",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Fixed dark theme for better visualization

# Apply theme to the app
st.markdown(
    f"""
    <style>
        :root {{
            --primary-color: {theme_config['primary_color']};
            --secondary-color: {theme_config['secondary_color']};
            --bg-color: {theme_config['bg_color']};
            --text-color: {theme_config['text_color']};
            --card-bg: {theme_config['card_bgcolor']};
            --grid-color: {theme_config['grid_color']};
        }}
        
        /* Main app styling */
        .main {{
            background-color: var(--bg-color);
            color: var(--text-color);
            padding: 2rem;
        }}
        
        /* Sidebar styling */
        .css-1d391kg, .css-1d391kg > div[data-testid="stVerticalBlock"] {{
            background-color: {theme_config['card_bgcolor']} !important;
        }}
        
        /* Buttons */
        .stButton>button {{
            background-color: var(--primary-color);
            color: white;
            border-radius: 4px;
            padding: 0.5rem 1rem;
            border: none;
            transition: all 0.3s ease;
        }}
        .stButton>button:hover {{
            background-color: {theme_config['secondary_color']};
            transform: translateY(-1px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }}
        
        /* Cards and metrics */
        .metric-card, .stMetric {{
            background-color: var(--card-bg) !important;
            border-radius: 0.5rem;
            padding: 1rem;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
        }}
        
        .metric-card:hover, .stMetric:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.15);
        }}
        
        /* Input fields */
        .stTextInput>div>div>input, 
        .stSelectbox>div>div>div>div,
        .stSlider>div>div>div>div {{
            background-color: var(--card-bg) !important;
            color: var(--text-color) !important;
            border-color: var(--grid-color) !important;
        }}
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
        }}
        
        .stTabs [data-baseweb="tab"] {{
            background-color: var(--card-bg);
            color: var(--text-color) !important;
            border-radius: 4px 4px 0 0;
            padding: 8px 16px;
            margin-right: 4px;
        }}
        
        .stTabs [aria-selected="true"] {{
            background-color: var(--primary-color) !important;
            color: white !important;
        }}
        
        /* Tables */
        .stDataFrame, .dataframe {{
            background-color: var(--card-bg) !important;
            color: var(--text-color) !important;
        }}
        
        .stDataFrame th, .dataframe th {{
            background-color: {theme_config['primary_color']} !important;
            color: white !important;
        }}
        
        .stDataFrame tr:nth-child(even) {{
            background-color: rgba(0,0,0,0.05) !important;
        }}
    </style>
    """,
    unsafe_allow_html=True
)

def get_tourism_regions():
    """Define tourism regions based on common travel patterns and geographic proximity"""
    return {
        'North America': ['USA', 'CAN', 'MEX', 'BMU', 'GRL'],
        'Central America & Caribbean': ['BLZ', 'CRI', 'SLV', 'GTM', 'HND', 'NIC', 'PAN', 'ATG', 'BHS', 'BRB', 'CUB', 'DMA', 'DOM', 'GRD', 'HTI', 'JAM', 'KNA', 'LCA', 'VCT', 'TTO'],
        'South America': ['ARG', 'BOL', 'BRA', 'CHL', 'COL', 'ECU', 'GUY', 'PRY', 'PER', 'SUR', 'URY', 'VEN'],
        'Western Europe': ['AND', 'AUT', 'BEL', 'FRA', 'DEU', 'LIE', 'LUX', 'MCO', 'NLD', 'CHE', 'GBR', 'IRL', 'ISL', 'NOR', 'SWE', 'DNK', 'FIN', 'ESP', 'PRT', 'ITA', 'GRC', 'MLT', 'SMR', 'VAT'],
        'Eastern Europe': ['ALB', 'BIH', 'BGR', 'HRV', 'CZE', 'EST', 'HUN', 'LVA', 'LTU', 'MKD', 'MDA', 'MNE', 'POL', 'ROU', 'SRB', 'SVK', 'SVN', 'UKR'],
        'Middle East': ['ARE', 'BHR', 'CYP', 'EGY', 'IRN', 'IRQ', 'ISR', 'JOR', 'KWT', 'LBN', 'OMN', 'PSE', 'QAT', 'SAU', 'SYR', 'TUR', 'YEM'],
        'North Africa': ['DZA', 'EGY', 'LBY', 'MAR', 'SDN', 'TUN', 'ESH'],
        'Sub-Saharan Africa': ['AGO', 'BEN', 'BWA', 'BFA', 'BDI', 'CMR', 'CPV', 'CAF', 'TCD', 'COM', 'COG', 'COD', 'CIV', 'DJI', 'GNQ', 'ERI', 'SWZ', 'ETH', 'GAB', 'GMB', 'GHA', 'GIN', 'GNB', 'KEN', 'LSO', 'LBR', 'MDG', 'MWI', 'MLI', 'MRT', 'MUS', 'MYT', 'MOZ', 'NAM', 'NER', 'NGA', 'REU', 'RWA', 'STP', 'SEN', 'SYC', 'SLE', 'SOM', 'ZAF', 'SSD', 'SHN', 'SDN', 'TZA', 'TGO', 'UGA', 'ZMB', 'ZWE'],
        'South Asia': ['AFG', 'BGD', 'BTN', 'IND', 'IRN', 'MDV', 'NPL', 'PAK', 'LKA'],
        'Southeast Asia': ['BRN', 'KHM', 'TLS', 'IDN', 'LAO', 'MYS', 'MMR', 'PHL', 'SGP', 'THA', 'VNM'],
        'East Asia': ['CHN', 'HKG', 'JPN', 'PRK', 'KOR', 'MAC', 'MNG', 'TWN'],
        'Oceania': ['AUS', 'FJI', 'PYF', 'GUM', 'KIR', 'MHL', 'FSM', 'NRU', 'NCL', 'NZL', 'MNP', 'PLW', 'PNG', 'WSM', 'SLB', 'TKL', 'TON', 'TUV', 'VUT', 'ASM', 'COK', 'NIU', 'PCN', 'TUV', 'WLF']
    }

def load_country_data():
    # Load country data with names and ISO3 codes
    countries_df = pd.read_csv('countries.csv')
    countries_df = countries_df[['alpha_3', 'name']].rename(columns={'alpha_3': 'ISO3', 'name': 'Country'})
    
    # Add tourism regions
    tourism_regions = get_tourism_regions()
    countries_df['Tourism_Region'] = 'Other'
    
    for region, codes in tourism_regions.items():
        countries_df.loc[countries_df['ISO3'].isin(codes), 'Tourism_Region'] = region
    
    return countries_df

def main():
    st.title("✈️ Passenger Traffic Analysis Dashboard")
    
    # Initialize axis swap variables
    if 'global_swap' not in st.session_state:
        st.session_state.global_swap = False
    if 'swap_heatmap' not in st.session_state:
        st.session_state.swap_heatmap = st.session_state.global_swap
    if 'swap_bars' not in st.session_state:
        st.session_state.swap_bars = st.session_state.global_swap
    
    # Load data
    df = pd.read_csv('monthly_passengers.csv')
    
    # Load country data and merge with passenger data
    countries_df = load_country_data()
    df = pd.merge(df, countries_df, on='ISO3', how='left')
    
    # Convert Year and Month to datetime for better filtering
    df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-' + df['Month'].astype(str) + '-01')
    
    # Create a consistent color map for countries
    all_countries = df['ISO3'].unique()
    # Use a color palette that's visually distinct and colorblind-friendly
    color_palette = px.colors.qualitative.Plotly
    color_cycle = color_palette * (len(all_countries) // len(color_palette) + 1)
    color_map = {country: color_cycle[i] for i, country in enumerate(all_countries)}
    
    # Sidebar filters
    st.sidebar.header('Analysis Mode')
    
    # Global/Country mode selector with right-aligned help
    st.markdown("""
    <style>
    div[data-testid='stSidebar'] div[data-testid='stRadio'] label p {
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
    }
    div[data-testid='stSidebar'] div[data-testid='stRadio'] label p:after {
        content: 'ⓘ';
        color: #9e9e9e;
        margin-left: 10px;
        font-size: 0.8em;
    }
    </style>
    """, unsafe_allow_html=True)
    
    analysis_mode = st.sidebar.radio(
        'Analysis Scope',
        ['Global View', 'Country View'],
        index=0,
        help='Switch between country-specific and global analysis',
        key='analysis_scope_radio'
    )
    
    # Traffic type selector with right-aligned tooltip
    traffic_type_help = """
    - **Total**: Total number of air passengers (thousands), from official statistics.
    - **Domestic**: Number of domestic air passengers (thousands), from official statistics.
    - **International**: Number of international air passengers (thousands), from official statistics.
    - **Total (Other Sources)**: Total air passengers (thousands) from other openly available data sources (if present).
    """
    
    traffic_type = st.sidebar.radio(
        'Traffic Type',
        options=['Total', 'Domestic', 'International', 'Total (Other Sources)'],
        format_func=lambda x: x.replace('Total_OS', 'Total (Other Sources)'),
        index=0,
        help=traffic_type_help,
        key='traffic_type_radio'
    )

    # Region selection for global view
    selected_region = None
    if analysis_mode == 'Global View':
        tourism_regions = get_tourism_regions()
        region_options = ['All Regions'] + sorted(tourism_regions.keys())
        selected_region = st.sidebar.selectbox(
            'Select Tourism Region',
            options=region_options,
            index=0,
            help='Filter by tourism region for global analysis'
        )
    
    if analysis_mode == 'Country View':
        # Country selector with names
        country_options = df[['ISO3', 'Country']].drop_duplicates()
        country_options['display'] = country_options['Country'] + ' (' + country_options['ISO3'] + ')'
        country_mapping = dict(zip(country_options['ISO3'], country_options['display']))
        
        # Set default country to USA if available, otherwise first 3 countries
        default_countries = ['USA'] if 'USA' in df['ISO3'].unique() else df['ISO3'].unique()[:3]
        selected_countries = st.sidebar.multiselect(
            'Select Countries',
            options=sorted(df['ISO3'].unique()),
            format_func=lambda x: f"{country_mapping.get(x, x)}",
            default=default_countries
        )
    else:  # Global View
        # For global view, filter by selected region if any
        if selected_region and selected_region != 'All Regions':
            selected_countries = list(set(get_tourism_regions()[selected_region]) & set(df['ISO3'].unique()))
            st.sidebar.info(f'Showing data for {selected_region} region ({len(selected_countries)} countries)')
        else:
            selected_countries = df['ISO3'].unique()
    
    # Add CSS to hide slider labels
    st.markdown("""
    <style>
    .stSlider [data-baseweb="slider"] {
        margin-bottom: 0;
    }
    .stSlider [data-baseweb="slider"] > div:first-child {
        margin-bottom: 0;
    }
    .stSlider [data-baseweb="slider"] > div:last-child {
        display: none;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Date range slider with proper date handling
    min_date = df['Date'].min()
    max_date = df['Date'].max()
    default_end = min(pd.Timestamp('2018-12-31'), max_date)
    
    # Convert to datetime.date for consistent handling
    min_date = min_date.to_pydatetime().date()
    max_date = max_date.to_pydatetime().date()
    default_end = default_end.to_pydatetime().date()
    
    # Date range slider with tooltip
    st.markdown("""
    <style>
    .stSlider .stTooltip {
        visibility: visible !important;
    }
    .stSlider [data-testid='stTooltip'] {
        position: relative;
        display: inline-block;
    }
    .stSlider [data-testid='stTooltip']:after {
        content: 'ⓘ';
        color: #9e9e9e;
        margin-left: 5px;
        font-size: 0.8em;
        vertical-align: middle;
    }
    </style>
    """, unsafe_allow_html=True)
    
    date_range = st.sidebar.slider(
        'Select Date Range',
        min_value=min_date,
        max_value=max_date,
        value=(min_date, default_end),
        format="MMM YYYY",
        help="Adjust the slider to filter data within your desired date range. The graph will update to show only the selected period.",
        key='date_range_slider'
    )
    
    # Convert back to datetime for filtering
    date_range = (pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1]))
    
    # Global axis controls will be added to the bottom of the sidebar later
    
    # Add global axis controls at the very bottom of the sidebar
    st.sidebar.markdown('---')
    st.sidebar.subheader('Global Axis Controls')
    new_global_swap = st.sidebar.checkbox('Swap All Axes', 
                                        value=st.session_state.global_swap, 
                                        help='Swap X and Y axes for all charts')
    
    # If the global swap state changed, update individual controls
    if new_global_swap != st.session_state.global_swap:
        st.session_state.global_swap = new_global_swap
        st.session_state.swap_heatmap = new_global_swap
        st.session_state.swap_bars = new_global_swap
        st.rerun()
    
    # Apply filters
    filtered_df = df[
        (df['Date'] >= date_range[0]) & 
        (df['Date'] <= date_range[1]) &
        (df['ISO3'].isin(selected_countries))
    ]
    
    # Add country display name to the filtered data and rename for clarity
    filtered_df = pd.merge(filtered_df, countries_df, on='ISO3', how='left')
    filtered_df = filtered_df.rename(columns={'Country_x': 'Country'})
    
    # KPI Cards
    st.subheader("Key Performance Indicators")
    
    if analysis_mode == 'Global View':
        # Global metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_passengers = filtered_df.groupby(['Date', 'ISO3'])['Total'].first().groupby('Date').sum().mean()
            st.metric("Avg. Daily Passengers (Global)", f"{total_passengers:,.0f}")
        
        with col2:
            growth = ((filtered_df.groupby(['Date', 'ISO3'])['Total'].first().groupby('Date').sum().pct_change().mean()) * 100)
            st.metric(
                "MoM Growth Rate", 
                f"{growth:.2f}%",
                help="Monthly Growth Rate: The average month-over-month percentage change in total passenger traffic. Calculated as the mean of monthly percentage changes in passenger counts."
            )
        
        with col3:
            countries_count = filtered_df['ISO3'].nunique()
            st.metric("Countries with Data", f"{countries_count}")
            
        with col4:
            avg_traffic = filtered_df.groupby('ISO3')['Total'].mean().mean()
            st.metric("Avg. Traffic per Country", f"{avg_traffic:,.0f}")
        
        # Add a note about the global view
        st.info("ℹ Global view shows aggregated statistics across all available countries.")
        
        # First chart section
        st.subheader("Passenger Traffic by Country")
    else:
        # Country-specific metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Passengers", f"{filtered_df['Total'].sum():,}")
        
        with col2:
            st.metric("Domestic Passengers", f"{filtered_df['Domestic'].sum():,}")
        
        with col3:
            st.metric("International Passengers", f"{filtered_df['International'].sum():,}")
            
        with col4:
            st.metric("Overseas Total", f"{filtered_df['Total_OS'].sum():,}")
    
    # Create the figure
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Add line for each country
    for country in filtered_df['ISO3'].unique():
        country_data = filtered_df[filtered_df['ISO3'] == country]
        fig.add_trace(
            go.Scatter(
                x=country_data['Date'],
                y=country_data[traffic_type],
                name=country,
                mode='lines+markers',
                line=dict(color=color_map[country], width=2),
                hovertemplate='<b>%{x|%Y-%m-%d}</b><br>' +
                f'<b>{traffic_type}:</b> %{{y:,}}<br>' +
                '<b>Country:</b> ' + country_data['Country'] + '<br>' +
                '<extra></extra>',
                showlegend=True
            ),
            secondary_y=False,
        )
    
    # Add time series analysis options
    if len(filtered_df['ISO3'].unique()) == 1:
        st.sidebar.markdown('---')
        st.sidebar.subheader('Time Series Analysis')
        
        # Add analysis options
        show_decomposition = st.sidebar.checkbox('Show Time Series Decomposition', key='decomp_checkbox')
        show_forecast = st.sidebar.checkbox('Show 12-Month Forecast', key='forecast_checkbox')
        
        # Get the selected country data
        country = filtered_df['ISO3'].iloc[0]
        country_data = filtered_df[filtered_df['ISO3'] == country].copy()
        
        # Time Series Decomposition
        if show_decomposition:
            st.markdown('### Time Series Decomposition')
            st.markdown('Shows the trend, seasonality, and residuals of the time series.')
            
            # Prepare data for decomposition
            ts_data = country_data.set_index('Date')[traffic_type].sort_index()
            
            # Handle missing values if any
            if ts_data.isnull().any():
                ts_data = ts_data.interpolate()
            
            # Perform decomposition
            try:
                decomposition = seasonal_decompose(ts_data, period=12, model='multiplicative')
                
                # Create subplots
                fig_decomp = make_subplots(
                    rows=4, 
                    cols=1,
                    subplot_titles=('Observed', 'Trend', 'Seasonal', 'Residuals')
                )
                
                # Add traces
                fig_decomp.add_trace(
                    go.Scatter(x=ts_data.index, y=ts_data, name='Observed'),
                    row=1, col=1
                )
                fig_decomp.add_trace(
                    go.Scatter(x=ts_data.index, y=decomposition.trend, name='Trend'),
                    row=2, col=1
                )
                fig_decomp.add_trace(
                    go.Scatter(x=ts_data.index, y=decomposition.seasonal, name='Seasonal'),
                    row=3, col=1
                )
                fig_decomp.add_trace(
                    go.Scatter(x=ts_data.index, y=decomposition.resid, name='Residual'),
                    row=4, col=1
                )
                
                # Update layout
                fig_decomp.update_layout(
                    height=800,
                    showlegend=False,
                    plot_bgcolor=theme_config['plot_bgcolor'],
                    paper_bgcolor=theme_config['paper_bgcolor'],
                    font=dict(color=theme_config['text_color']),
                    xaxis=dict(gridcolor=theme_config['grid_color']),
                    yaxis=dict(gridcolor=theme_config['grid_color']),
                    xaxis2=dict(gridcolor=theme_config['grid_color']),
                    yaxis2=dict(gridcolor=theme_config['grid_color']),
                    xaxis3=dict(gridcolor=theme_config['grid_color']),
                    yaxis3=dict(gridcolor=theme_config['grid_color']),
                    xaxis4=dict(gridcolor=theme_config['grid_color']),
                    yaxis4=dict(gridcolor=theme_config['grid_color']),
                )
                
                st.plotly_chart(fig_decomp, use_container_width=True)
                
            except Exception as e:
                st.error(f"Error in time series decomposition: {str(e)}")
    
    # Add forecasting if enabled
    if len(filtered_df['ISO3'].unique()) == 1 and show_forecast:
        country = filtered_df['ISO3'].iloc[0]
        country_data = filtered_df[filtered_df['ISO3'] == country].copy()
        
        # Prepare data for Prophet - ensure we're working with the right date format
        df_prophet = pd.DataFrame({
            'ds': pd.to_datetime(country_data['Date']).dt.normalize(),
            'y': country_data[traffic_type].values
        })
        
        # Initialize and fit the model
        model = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=False,
            daily_seasonality=False,
            seasonality_mode='multiplicative'
        )
        
        with st.spinner('Generating forecast...'):
            try:
                model.fit(df_prophet)
                
                # Create future dates for forecasting (12 months)
                future_dates = model.make_future_dataframe(
                    periods=12, 
                    freq='MS',  # Monthly frequency at start of month
                    include_history=False
                )
                
                # Generate forecast
                forecast = model.predict(future_dates)
                
                # Convert dates to datetime64[ns] for compatibility
                forecast['ds'] = pd.to_datetime(forecast['ds']).dt.normalize()
                
                # Add forecast to the plot
                fig.add_trace(
                    go.Scatter(
                        x=forecast['ds'],
                        y=forecast['yhat'],
                        mode='lines',
                        name=f'{country} Forecast',
                        line=dict(color=color_map[country], width=2, dash='dash'),
                        showlegend=True
                    ),
                    secondary_y=False,
                )
                
                # Add confidence interval
                fig.add_trace(
                    go.Scatter(
                        x=forecast['ds'].tolist() + forecast['ds'].tolist()[::-1],
                        y=forecast['yhat_upper'].tolist() + forecast['yhat_lower'].tolist()[::-1],
                        fill='toself',
                        fillcolor=f"rgba({int(color_map[country][1:3], 16)}, {int(color_map[country][3:5], 16)}, {int(color_map[country][5:7], 16)}, 0.2)",
                        line=dict(color='rgba(255,255,255,0)'),
                        hoverinfo="skip",
                        showlegend=False,
                        name='Confidence Interval'
                    ),
                    secondary_y=False,
                )
                
                # Add vertical line to separate historical data from forecast
                last_date = country_data['Date'].max()
                fig.add_vline(
                    x=last_date,
                    line_dash="dash",
                    line_color=color_map[country],
                    opacity=0.7,
                    annotation_text="Forecast Start",
                    annotation_position="top right"
                )
                
            except Exception as e:
                st.error(f"Error generating forecast: {str(e)}")

    # Update layout with theme colors
    fig.update_layout(
        title=dict(
            text=f"{traffic_type} Passenger Traffic Over Time",
            x=0,
            xanchor='left',
            font=dict(
                size=16,
                color='#FAFAFA',
                family='Arial, sans-serif'
            )
        ),
        height=400,  # Reduced height for more compact view
        margin=dict(t=40, b=60, l=60, r=30),  # Consistent top margin with other charts
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(
            family='Arial, sans-serif',
            color='#FAFAFA',
            size=12
        ),
        xaxis=dict(
            showgrid=False,
            linecolor='#2A2D3D',
            tickfont=dict(color='#FAFAFA'),
            automargin=True
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='#2A2D3D',
            linecolor='#2A2D3D',
            tickfont=dict(color='#FAFAFA'),
            automargin=True
        ),
        legend_title_text='Country (ISO3)',
        legend=dict(
            bgcolor='rgba(0,0,0,0)',
            font=dict(color='#FAFAFA')
        ),
        hovermode='x unified',
        hoverlabel=dict(
            bgcolor='#1E2130',
            font_size=12,
            font_family='Arial, sans-serif',
            bordercolor='#2A2D3D'
        )
    )

    # Update y-axes titles
    fig.update_yaxes(title_text="Number of Passengers", secondary_y=False)
    fig.update_yaxes(showticklabels=False, secondary_y=True)

    # Display the time series chart
    st.plotly_chart(fig, use_container_width=True)
    
    # Monthly breakdown
    st.markdown('---')
    st.subheader("Monthly Breakdown")
    
    # Pivot data for heatmap with axis swapping support
    if st.session_state.swap_heatmap:
        # Transposed view: years as rows, months as columns
        heatmap_data = filtered_df.pivot_table(
            index='Year',
            columns='Month',
            values=traffic_type,
            aggfunc='sum'
        )
        x_title = "Month"
        y_title = "Year"
    else:
        # Standard view: months as rows, years as columns
        heatmap_data = filtered_df.pivot_table(
            index='Month',
            columns='Year',
            values=traffic_type,
            aggfunc='sum'
        )
        x_title = "Year"
        y_title = "Month"

    # Create heatmap
    fig = px.imshow(
        heatmap_data,
        labels=dict(x=x_title, y=y_title, color="Passengers"),
        x=heatmap_data.columns,
        y=heatmap_data.index,
        aspect="auto",
        color_continuous_scale='Viridis',
        title=f'Monthly {traffic_type} Passenger Heatmap'
    )
    
    # Update layout
    fig.update_xaxes(side="bottom")
    fig.update_layout(
        xaxis_title=x_title,
        yaxis_title=y_title,
        coloraxis_colorbar=dict(title="Passengers"),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#FAFAFA'),
        hovermode='x unified',
        hoverlabel=dict(
            bgcolor='#1E2130',
            font_size=12,
            font_family='Arial, sans-serif',
            bordercolor='#2A2D3D'
        )
    )
    
    # Display the heatmap
    st.plotly_chart(fig, use_container_width=True)
    
    # Heatmap axis control - positioned below the chart and aligned right
    _, col2 = st.columns([4, 1])
    with col2:
        new_swap_heatmap = st.checkbox('Swap Heatmap Axes', 
                                     value=st.session_state.swap_heatmap,
                                     help='Swap X and Y axes for this heatmap')
    
    # Update heatmap swap state if changed
    if new_swap_heatmap != st.session_state.swap_heatmap:
        st.session_state.swap_heatmap = new_swap_heatmap
        st.rerun()
    
    # Add some spacing
    st.markdown('---')

    # Country comparison with year selector
    st.subheader("Passenger Traffic by Country")
    
    # Add year selector
    available_years = sorted(filtered_df['Year'].unique(), reverse=True)
    selected_year = st.selectbox(
        'Select a year (or "All Years" for total)',
        options=['All Years'] + available_years,
        index=0
    )
    
    # Filter data based on selection
    if selected_year == 'All Years':
        # Use all data, group by country
        country_data = filtered_df.groupby(['ISO3', 'Country']).agg({
            'Total': 'sum',
            'Domestic': 'sum',
            'International': 'sum',
            'Total_OS': 'sum'
        }).reset_index()
        title_suffix = "(All Years)"
    else:
        # Filter for selected year
        country_data = filtered_df[filtered_df['Year'] == selected_year].groupby(['ISO3', 'Country']).agg({
            'Total': 'sum',
            'Domestic': 'sum',
            'International': 'sum',
            'Total_OS': 'sum'
        }).reset_index()
        title_suffix = f"({selected_year})"
    
    # Filter out countries with zero or missing values for the selected traffic type
    country_data = country_data[country_data[traffic_type] > 0].copy()
    
    # Only create the chart if we have data
    if not country_data.empty:
        # Sort by selected traffic type in descending order
        country_data = country_data.sort_values(traffic_type, ascending=False)
        
        # Create a color map for countries
        unique_countries = country_data['ISO3'].unique()
        color_cycle = px.colors.qualitative.Plotly
        color_map = {country: color_cycle[i % len(color_cycle)] 
                    for i, country in enumerate(unique_countries)}
        
        # Create the bar chart with axis swapping support
        if st.session_state.swap_bars:
            fig_country = px.bar(
                country_data,
                y='ISO3',
                x=traffic_type,
                color='ISO3',
                color_discrete_map=color_map,
                title=f'Countries by {traffic_type} Passengers {title_suffix}',
                labels={
                    'ISO3': 'Country (ISO3)',
                    traffic_type: 'Number of Passengers',
                    'Country': 'Country Name'
                },
                hover_data={'Country': True},
                height=500
            )
        else:
            fig_country = px.bar(
                country_data,
                x='ISO3',
                y=traffic_type,
                color='ISO3',
                color_discrete_map=color_map,
                title=f'Countries by {traffic_type} Passengers {title_suffix}',
                labels={
                    'ISO3': 'Country (ISO3)',
                    traffic_type: 'Number of Passengers',
                    'Country': 'Country Name'
                },
                hover_data={'Country': True},
                height=500
            )
    else:
        # Set fig_country to None if no data
        fig_country = None
        st.warning(f"No data available for {traffic_type} passengers in the selected time period and countries.")
    
    # Update layout
    fig_country.update_layout(
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(
            family='Arial, sans-serif',
            color='#FAFAFA',
            size=12
        ),
        xaxis=dict(
            showgrid=not st.session_state.swap_bars,  # Only show grid for y-axis when in vertical mode
            linecolor='#2A2D3D',
            tickfont=dict(color='#FAFAFA'),
            categoryorder='total descending' if not st.session_state.swap_bars else None
        ),
        yaxis=dict(
            showgrid=st.session_state.swap_bars,  # Only show grid for x-axis when in horizontal mode
            gridcolor='#2A2D3D',
            linecolor='#2A2D3D',
            tickfont=dict(color='#FAFAFA'),
            categoryorder='total ascending' if st.session_state.swap_bars else None
        ),
        margin=dict(t=60, b=60, l=60, r=30),
        hoverlabel=dict(
            bgcolor='#1E2130',
            font_size=12,
            font_family='Arial, sans-serif',
            bordercolor='#2A2D3D'
        )
    )
    
    # No debug information
    
    # Display the bar chart if we have data
    if fig_country is not None:
        try:
            st.plotly_chart(fig_country, use_container_width=True)
            
            # Bar chart axis control - positioned below the chart and aligned right
            _, col2 = st.columns([4, 1])
            with col2:
                new_swap_bars = st.checkbox('Swap Bar Chart Axes', 
                                          value=st.session_state.swap_bars,
                                          help='Swap X and Y axes for this bar chart')
            
            # Update bar chart swap state if changed
            if new_swap_bars != st.session_state.swap_bars:
                st.session_state.swap_bars = new_swap_bars
                st.rerun()
                
        except Exception as e:
            st.error(f"Error displaying chart: {str(e)}")
            st.write("Figure info:", fig_country)
    else:
        # Show a disabled checkbox when no data is available
        st.checkbox('Swap Bar Chart Axes', 
                   value=st.session_state.swap_bars,
                   help='No data available to swap axes',
                   disabled=True)
    
    # Update bar chart swap state if changed
    if new_swap_bars != st.session_state.swap_bars:
        st.session_state.swap_bars = new_swap_bars
        st.rerun()
    
    # Display the raw data table
    st.subheader("Raw Data")
    display_columns = ['ISO3', 'Country', 'Year', 'Month', 'Total', 'Domestic', 'International', 'Total_OS']
    display_df = filtered_df[display_columns].sort_values(['Year', 'Month', 'ISO3'])
    
    # Format numbers with thousands separators
    for col in ['Total', 'Domestic', 'International', 'Total_OS']:
        display_df[col] = display_df[col].apply(lambda x: f"{x:,}")

    st.dataframe(
        display_df,
        use_container_width=True,
        height=400,
        hide_index=True
    )

if __name__ == "__main__":
    main()

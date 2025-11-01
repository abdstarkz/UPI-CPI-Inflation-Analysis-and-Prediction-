import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.data_processing import DataProcessor
from src.visualizations import Visualizer
from src.predictions import Predictor

# Page configuration
st.set_page_config(
    page_title="CPI & UPI Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS with modern design
st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container */
    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #e8eef5 100%);
        padding: 2rem;
    }
    
    /* Header styles */
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
        padding: 1rem 0;
        animation: fadeInDown 0.8s ease-in-out;
    }
    
    .sub-header {
        text-align: center;
        color: #6b7280;
        font-size: 1.1rem;
        margin-bottom: 2rem;
        font-weight: 400;
    }
    
    /* Metric Cards */
    div[data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #1f2937;
    }
    
    div[data-testid="stMetricLabel"] {
        font-size: 0.9rem;
        font-weight: 600;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    div[data-testid="stMetricDelta"] {
        font-size: 0.9rem;
        font-weight: 600;
    }
    
    /* Metric container enhancement */
    div[data-testid="metric-container"] {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        border: 1px solid #e5e7eb;
        transition: all 0.3s ease;
    }
    
    div[data-testid="metric-container"]:hover {
        transform: translateY(-4px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f9fafb 100%);
        border-right: 1px solid #e5e7eb;
    }
    
    section[data-testid="stSidebar"] > div {
        padding-top: 2rem;
    }
    
    /* Sidebar headers */
    .sidebar .sidebar-content {
        background: white;
    }
    
    /* Radio buttons */
    div[role="radiogroup"] label {
        background: white;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin: 0.25rem 0;
        border: 2px solid #e5e7eb;
        transition: all 0.2s ease;
        cursor: pointer;
    }
    
    div[role="radiogroup"] label:hover {
        border-color: #667eea;
        background: #f0f4ff;
    }
    
    div[role="radiogroup"] label[data-checked="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-color: transparent;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px -1px rgba(102, 126, 234, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(102, 126, 234, 0.5);
    }
    
    /* Input fields */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > select,
    .stMultiSelect > div > div {
        border-radius: 8px;
        border: 2px solid #e5e7eb;
        padding: 0.75rem;
        transition: all 0.2s ease;
        background: white;
    }
    
    .stTextInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Date input */
    .stDateInput > div > div > input {
        border-radius: 8px;
        border: 2px solid #e5e7eb;
        padding: 0.75rem;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: white;
        border-radius: 8px;
        border: 2px solid #e5e7eb;
        padding: 1rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .streamlit-expanderHeader:hover {
        border-color: #667eea;
        background: #f0f4ff;
    }
    
    /* Info boxes */
    .stAlert {
        border-radius: 12px;
        border: none;
        padding: 1rem 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    /* Section divider */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, #e5e7eb, transparent);
        margin: 2rem 0;
    }
    
    /* Chart containers */
    .js-plotly-plot {
        border-radius: 12px;
        background: white;
        padding: 1rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: white;
        border-radius: 12px;
        padding: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: #f0f4ff;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }
    
    /* Slider */
    .stSlider > div > div > div {
        color: #667eea;
    }
    
    /* DataFrame */
    .dataframe {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    /* Animations */
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    /* Section cards */
    .section-card {
        background: white;
        border-radius: 16px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        border: 1px solid #e5e7eb;
        animation: fadeIn 0.5s ease-in-out;
    }
    
    /* Badge styling */
    .badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.875rem;
        font-weight: 600;
        margin: 0.25rem;
    }
    
    .badge-primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    .badge-success {
        background: #10b981;
        color: white;
    }
    
    .badge-warning {
        background: #f59e0b;
        color: white;
    }
    
    /* Icon styling */
    .icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
    }
    
    /* Tooltip enhancement */
    [data-baseweb="tooltip"] {
        border-radius: 8px;
        padding: 0.5rem 1rem;
        background: #1f2937;
        color: white;
        font-size: 0.875rem;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize with loading animation
@st.cache_data(show_spinner=False)
def load_data():
    processor = DataProcessor(
        'data/raw/CPI_Data_2020_2025.csv',
        'data/raw/UPI_Monthly_2021_2025.csv',
        'data/raw/Statewise_CPI_2020_2025.csv',
        'data/raw/Statewise_UPI_2024_2025.csv',
        'data/raw/Product_CPI_2020_2025.csv',
        state_inflation_path='data/raw/Statewise_Inflation_2020_2025.csv'
    )
    
    cpi_df = processor.clean_cpi_data()
    upi_df = processor.clean_upi_data()
    state_cpi_df = processor.clean_state_cpi_data()
    state_upi_df = processor.clean_state_upi_data()
    product_cpi_df = processor.clean_product_cpi_data(processor.product_cpi_df)
    state_inflation_df = processor.clean_state_inflation_data(processor.state_inflation_df)

    return cpi_df, upi_df, state_cpi_df, state_upi_df, product_cpi_df, state_inflation_df, processor

# Loading animation
with st.spinner('🚀 Loading dashboard data...'):
    cpi_df, upi_df, state_cpi_df, state_upi_df, product_cpi_df, state_inflation_df, processor = load_data()
    viz = Visualizer()

# Header with animation
st.markdown('<h1 class="main-header">📊 India Economic Analytics Dashboard</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Consumer Price Index & UPI Transaction Analysis (2020-2025)</p>', unsafe_allow_html=True)

# Sidebar with enhanced design
with st.sidebar:
    st.markdown("### 🎯 Control Panel")
    st.markdown("---")
    
    # Dashboard type with icons
    dashboard_type = st.radio(
        "📍 Select Dashboard",
        ["🏪 CPI Analysis", "💳 UPI Analysis", "🔮 Predictions"],
        label_visibility="collapsed"
    )
    dashboard_type = dashboard_type.split(" ", 1)[1]  # Remove emoji
    
    st.markdown("---")
    st.markdown("### 📅 Time Period")
    
    # Year filter with better UI
    years = sorted(cpi_df['Year'].unique()) if not cpi_df.empty else []
    selected_years = st.multiselect(
        "Select Years",
        years,
        default=years if years else [],
        help="Choose one or more years to analyze"
    )
    
    # Date range with calendar icon
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input(
            "Start Date",
            value=pd.to_datetime('2020-01-01'),
            min_value=pd.to_datetime('2020-01-01'),
            max_value=pd.to_datetime('2025-12-31')
        )
    with col2:
        end_date = st.date_input(
            "End Date",
            value=pd.to_datetime('2025-12-31'),
            min_value=pd.to_datetime('2020-01-01'),
            max_value=pd.to_datetime('2025-12-31')
        )
    
    start_date = pd.to_datetime(start_date)
    end_date = pd.to_datetime(end_date)
    
    st.markdown("---")
    st.markdown("### 🗺️ Geographic Filter")
    
    # State filter with enhanced search
    states = []
    if state_cpi_df is not None and not state_cpi_df.empty:
        states.extend(state_cpi_df['State'].unique())
    if state_upi_df is not None and not state_upi_df.empty:
        states.extend(state_upi_df['State'].unique())
    if state_inflation_df is not None and not state_inflation_df.empty:
        states.extend(state_inflation_df['State'].unique())
    states = sorted(list(set(states)))
    
    if 'All India' not in states:
        states.insert(0, 'All India')
    
    state_search = st.text_input(
        "🔍 Search States",
        placeholder="Type to search...",
        help="Search for states by name"
    )
    
    if state_search:
        filtered_states = [s for s in states if state_search.lower() in s.lower()]
        if filtered_states:
            st.success(f"✅ Found {len(filtered_states)} state(s)")
            selected_states = st.multiselect(
                "Select States",
                filtered_states,
                default=['All India'] if 'All India' in filtered_states else filtered_states[:3]
            )
        else:
            st.warning("⚠️ No states found")
            selected_states = st.multiselect("Select States", states, default=['All India'])
    else:
        selected_states = st.multiselect(
            "Select States",
            states,
            default=['All India'],
            help="Choose states to compare"
        )
    
    st.markdown("---")
    
    # Display current selection with badges
    if selected_states:
        st.markdown("### 📊 Current Selection")
        if 'All India' in selected_states and len(selected_states) == 1:
            st.info("🇮🇳 Showing: **Average of all states**")
        elif 'All India' in selected_states:
            st.info(f"🇮🇳 All India + **{len(selected_states)-1}** state(s)")
        else:
            st.info(f"📍 **{len(selected_states)}** selected state(s)")
    
    # Quick stats in sidebar
    if not cpi_df.empty:
        st.markdown("---")
        st.markdown("### 📈 Quick Stats")
        st.metric("Data Points", f"{len(cpi_df):,}", help="Total CPI data points")
        st.metric("States Covered", f"{len(states)}", help="Number of states/UTs")
        st.metric("Time Span", f"{len(years)} years", help="Years of data available")

# Main content area with filter logic
filtered_state_cpi = pd.DataFrame()
if state_cpi_df is not None and not state_cpi_df.empty:
    filtered_state_cpi = state_cpi_df[
        (state_cpi_df['Year'].isin(selected_years)) &
        (state_cpi_df['Date'] >= start_date) &
        (state_cpi_df['Date'] <= end_date)
    ].copy()
    
    if selected_states:
        if 'All India' in selected_states:
            all_states_data = filtered_state_cpi[filtered_state_cpi['State'] != 'All India'].copy()
            if not all_states_data.empty:
                all_india_avg = all_states_data.groupby('Date').agg({
                    'CPI_Index': 'mean',
                    'Inflation_Rate': 'mean',
                    'Year': 'first',
                    'Month': 'first'
                }).reset_index()
                all_india_avg['State'] = 'All India'
                
                if len(selected_states) == 1:
                    filtered_state_cpi = all_india_avg
                else:
                    other_states = [s for s in selected_states if s != 'All India']
                    other_states_data = filtered_state_cpi[filtered_state_cpi['State'].isin(other_states)]
                    filtered_state_cpi = pd.concat([all_india_avg, other_states_data], ignore_index=True)
        else:
            filtered_state_cpi = filtered_state_cpi[filtered_state_cpi['State'].isin(selected_states)]

def render_enhanced_lifestyle_analysis(state_cpi_df, state_upi_df, product_cpi_df, 
                                       cpi_forecast_df, upi_forecast_df, forecast_months):
    """
    Render enhanced lifestyle and suitability analysis with detailed breakdowns.
    """
    st.markdown("### 🎯 Enhanced Lifestyle & Suitability Analysis")
    st.write("Get personalized recommendations based on comprehensive economic factors")
    
    # User preferences form
    with st.form("lifestyle_preferences"):
        st.markdown("#### 👤 Your Profile")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            cost_pref = st.selectbox(
                "💰 Cost of Living Preference",
                ['Any', 'Low', 'Medium', 'High'],
                help="Select your preferred cost of living level"
            )
            
            career_stage = st.selectbox(
                "💼 Career Stage",
                ['Entry Level', 'Mid Career', 'Senior Level', 'Retired'],
                help="Your current career stage"
            )
        
        with col2:
            family_size = st.slider(
                "👨‍👩‍👧‍👦 Family Size",
                1, 8, 3,
                help="Number of family members"
            )
            
            lifestyle_pref = st.selectbox(
                "🏙️ Lifestyle Preference",
                ['Urban', 'Suburban', 'Rural'],
                help="Preferred living environment"
            )
        
        with col3:
            upbringing_state = st.selectbox(
                "🏠 Home State",
                sorted(state_cpi_df['State'].unique()),
                help="Your home state for familiarity bonus"
            )
            
            priority = st.selectbox(
                "🎯 Priority Factor",
                ['Balanced', 'Low Cost', 'Digital Economy', 'Stability', 'Growth'],
                help="What matters most to you?"
            )
        
        submitted = st.form_submit_button("🔍 Analyze & Generate Recommendations", type="primary")
    
    if submitted:
        with st.spinner("🔄 Analyzing suitability across all states..."):
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                # Initialize predictor
                status_text.text("Initializing analysis engine...")
                progress_bar.progress(10)
                
                predictor = Predictor(pd.DataFrame(), 'Date', [])
                
                # Adjust weights based on priority
                weight_adjustments = {
                    'Balanced': {'economic': 0.25, 'digital': 0.20, 'affordability': 0.25, 'growth': 0.15, 'stability': 0.15},
                    'Low Cost': {'economic': 0.15, 'digital': 0.15, 'affordability': 0.40, 'growth': 0.15, 'stability': 0.15},
                    'Digital Economy': {'economic': 0.20, 'digital': 0.35, 'affordability': 0.20, 'growth': 0.15, 'stability': 0.10},
                    'Stability': {'economic': 0.20, 'digital': 0.15, 'affordability': 0.20, 'growth': 0.10, 'stability': 0.35},
                    'Growth': {'economic': 0.20, 'digital': 0.20, 'affordability': 0.15, 'growth': 0.35, 'stability': 0.10}
                }
                
                weights = weight_adjustments.get(priority, weight_adjustments['Balanced'])
                
                # Generate forecasts
                status_text.text("Generating economic forecasts...")
                progress_bar.progress(30)
                
                # CPI forecasts
                all_cpi_forecasts = []
                for state in state_cpi_df['State'].unique():
                    state_data = state_cpi_df[state_cpi_df['State'] == state].copy()
                    if not state_data.empty and 'CPI_Index' in state_data.columns:
                        try:
                            pred = Predictor(state_data, 'Date', ['CPI_Index'])
                            forecast = pred.advanced_forecast(periods=forecast_months)
                            if not forecast.empty:
                                forecast['State'] = state
                                all_cpi_forecasts.append(forecast)
                        except:
                            pass
                
                state_cpi_forecast_df = pd.concat(all_cpi_forecasts, ignore_index=True) if all_cpi_forecasts else pd.DataFrame()
                progress_bar.progress(50)
                
                # UPI forecasts
                status_text.text("Analyzing digital economy trends...")
                all_upi_forecasts = []
                if state_upi_df is not None and not state_upi_df.empty:
                    for state in state_upi_df['State'].unique():
                        state_data = state_upi_df[state_upi_df['State'] == state].copy()
                        if not state_data.empty:
                            try:
                                pred = Predictor(state_data, 'Date', ['Transaction_Volume_Millions'])
                                forecast = pred.advanced_forecast(periods=forecast_months)
                                if not forecast.empty:
                                    forecast['State'] = state
                                    all_upi_forecasts.append(forecast)
                            except:
                                pass
                
                state_upi_forecast_df = pd.concat(all_upi_forecasts, ignore_index=True) if all_upi_forecasts else pd.DataFrame()
                progress_bar.progress(70)
                
                # Run suitability analysis
                status_text.text("Calculating suitability scores...")
                user_prefs = {
                    'cost_of_living': cost_pref,
                    'career_stage': career_stage,
                    'family_size': family_size,
                    'lifestyle': lifestyle_pref,
                    'priority': priority
                }
                
                product_cpi_safe = product_cpi_df if product_cpi_df is not None else pd.DataFrame()
                
                suitability_df = predictor.analyze_future_suitability(
                    user_prefs, upbringing_state, state_cpi_df, product_cpi_safe,
                    state_cpi_forecast_df, state_upi_forecast_df
                )
                
                progress_bar.progress(90)
                
                # Generate recommendations
                status_text.text("Generating personalized recommendations...")
                recommendations = predictor.generate_lifestyle_recommendations(suitability_df, top_n=10)
                
                # Calculate QOL Index
                qol_df = predictor.calculate_quality_of_life_index(state_cpi_df, state_upi_df)
                
                progress_bar.progress(100)
                status_text.text("✅ Analysis Complete!")
                
                st.success("🎉 Your Personalized Analysis is Ready!")
                
                # Display results
                st.markdown("---")
                st.markdown("## 📊 Your Results")
                
                # Top recommendations with cards
                st.markdown("### 🏆 Top Recommended States for You")
                
                top_5 = suitability_df.head(5)
                
                for idx, (_, row) in enumerate(top_5.iterrows()):
                    with st.expander(
                        f"#{idx+1} - {row['State']} (Score: {row['Suitability_Score']:.1f}/100)",
                        expanded=(idx == 0)
                    ):
                        col1, col2, col3 = st.columns([2, 2, 1])
                        
                        with col1:
                            st.markdown("#### 📊 Score Breakdown")
                            st.write(f"🏪 Economic Match: {row['Economic_Score']:.1f}/25")
                            st.write(f"💰 Affordability: {row['Affordability_Score']:.1f}/20")
                            st.write(f"📈 Growth Potential: {row['Growth_Potential']:.1f}/15")
                        
                        with col2:
                            st.write(f"💳 Digital Economy: {row['Digital_Economy']:.1f}/20")
                            st.write(f"🔒 Stability: {row['Stability_Score']:.1f}/10")
                            st.write(f"🏠 Familiarity: {row['Familiarity_Bonus']:.1f}/10")
                        
                        with col3:
                            # Rating badge
                            recommendation = row.get('Recommendation', 'Consider')
                            if recommendation == 'Excellent Match':
                                st.success(f"⭐⭐⭐⭐⭐\n\n{recommendation}")
                            elif recommendation == 'Good Match':
                                st.info(f"⭐⭐⭐⭐\n\n{recommendation}")
                            elif recommendation == 'Consider':
                                st.warning(f"⭐⭐⭐\n\n{recommendation}")
                            else:
                                st.error(f"⭐⭐\n\n{recommendation}")
                        
                        # Recommendation summary
                        if row['State'] in recommendations:
                            rec_data = recommendations[row['State']]
                            st.markdown(f"**Summary:** {rec_data['summary']}")
                            if rec_data['strengths']:
                                st.markdown(f"**Key Strengths:** {', '.join(rec_data['strengths'])}")
                            st.progress(rec_data['confidence'] / 100)
                            st.caption(f"Confidence Level: {rec_data['confidence']}%")
                
                # Comparison chart
                st.markdown("### 📊 Suitability Comparison")
                fig_comparison = px.bar(
                    top_5,
                    x='State',
                    y=['Economic_Score', 'Affordability_Score', 'Growth_Potential', 
                       'Digital_Economy', 'Stability_Score', 'Familiarity_Bonus'],
                    title="Score Components Comparison (Top 5 States)",
                    barmode='stack',
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig_comparison.update_layout(height=500, yaxis_title="Score", xaxis_title="State")
                st.plotly_chart(fig_comparison, use_container_width=True)
                
                # Radar chart for top 3
                st.markdown("### 🎯 Detailed Profile Comparison")
                top_3 = suitability_df.head(3)
                
                categories = ['Economic', 'Affordability', 'Growth', 'Digital', 'Stability']
                
                fig_radar = go.Figure()
                
                for _, row in top_3.iterrows():
                    fig_radar.add_trace(go.Scatterpolar(
                        r=[
                            row['Economic_Score']/25*100,
                            row['Affordability_Score']/20*100,
                            row['Growth_Potential']/15*100,
                            row['Digital_Economy']/20*100,
                            row['Stability_Score']/10*100
                        ],
                        theta=categories,
                        fill='toself',
                        name=row['State']
                    ))
                
                fig_radar.update_layout(
                    polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                    showlegend=True,
                    title="Profile Comparison (Normalized Scores)",
                    height=500
                )
                st.plotly_chart(fig_radar, use_container_width=True)
                
                # Quality of Life Index
                st.markdown("### 🌟 Quality of Life Index")
                qol_merged = suitability_df.merge(qol_df[['State', 'QOL_Index', 'QOL_Rating']], 
                                                 on='State', how='left')
                
                fig_qol = px.scatter(
                    qol_merged.head(15),
                    x='Suitability_Score',
                    y='QOL_Index',
                    size='Affordability_Score',
                    color='QOL_Rating',
                    hover_name='State',
                    title="Suitability vs Quality of Life",
                    labels={'Suitability_Score': 'Suitability Score', 'QOL_Index': 'QOL Index'},
                    color_discrete_sequence=px.colors.qualitative.Set2
                )
                fig_qol.update_layout(height=500)
                st.plotly_chart(fig_qol, use_container_width=True)
                
                # Complete rankings table
                with st.expander("📋 View Complete Rankings", expanded=False):
                    display_df = suitability_df[[
                        'Rank', 'State', 'Suitability_Score', 'Recommendation',
                        'Economic_Score', 'Affordability_Score', 'Growth_Potential',
                        'Digital_Economy', 'Stability_Score', 'Confidence_Level'
                    ]].copy()
                    
                    # Style the dataframe
                    st.dataframe(
                        display_df.style.background_gradient(subset=['Suitability_Score'], cmap='RdYlGn')
                                       .background_gradient(subset=['Confidence_Level'], cmap='Blues')
                                       .format({'Suitability_Score': '{:.1f}',
                                              'Economic_Score': '{:.1f}',
                                              'Affordability_Score': '{:.1f}',
                                              'Growth_Potential': '{:.1f}',
                                              'Digital_Economy': '{:.1f}',
                                              'Stability_Score': '{:.1f}',
                                              'Confidence_Level': '{:.0f}%'}),
                        use_container_width=True
                    )
                
                # Export option
                st.markdown("### 💾 Export Your Results")
                csv = suitability_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Complete Analysis (CSV)",
                    data=csv,
                    file_name=f"lifestyle_analysis_{upbringing_state}_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
                
            except Exception as e:
                st.error(f"❌ Error during analysis: {str(e)}")
                st.info("💡 Tip: Try selecting different preferences or check if all data sources are available.")
            finally:
                progress_bar.empty()
                status_text.empty()

# ===== CPI DASHBOARD =====
if dashboard_type == "CPI Analysis":
    st.markdown("## 📈 Consumer Price Index Analysis")
    st.markdown("Track inflation trends, state-wise comparisons, and product-level price changes")
    
    # Key Metrics Row with icons
    if not filtered_state_cpi.empty:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            latest_cpi = filtered_state_cpi['CPI_Index'].iloc[-1]
            latest_inflation = filtered_state_cpi['Inflation_Rate'].iloc[-1]
            st.metric(
                "📊 Latest CPI",
                f"{latest_cpi:.2f}",
                delta=f"{latest_inflation:.2f}%" if pd.notna(latest_inflation) else None,
                help="Current Consumer Price Index value"
            )
        
        with col2:
            if not state_inflation_df.empty:
                avg_inflation = state_inflation_df['Inflation_Rate'].mean()
                st.metric(
                    "📈 Avg Inflation",
                    f"{avg_inflation:.2f}%",
                    help="Average inflation rate across all states"
                )
        
        with col3:
            if not state_inflation_df.empty:
                max_inflation = state_inflation_df['Inflation_Rate'].max()
                st.metric(
                    "🔥 Max Inflation",
                    f"{max_inflation:.2f}%",
                    delta="Highest",
                    delta_color="inverse",
                    help="Highest inflation rate recorded"
                )
        
        with col4:
            if not state_inflation_df.empty:
                min_inflation = state_inflation_df['Inflation_Rate'].min()
                st.metric(
                    "❄️ Min Inflation",
                    f"{min_inflation:.2f}%",
                    delta="Lowest",
                    delta_color="normal",
                    help="Lowest inflation rate recorded"
                )
    
    st.markdown("---")
    
    # Tabbed interface for better organization
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Trends", "🗺️ Geographic", "🔥 Heatmaps", "📋 Data & Analysis"])
    
    with tab1:
        st.markdown("### 📅 Time Series Analysis")
        
        if not filtered_state_cpi.empty:
            fig1 = viz.plot_time_series(
                filtered_state_cpi, 'Date', 'CPI_Index', 'State',
                "CPI Index Trend Over Time", y_axis_title="CPI Index"
            )
            st.plotly_chart(fig1, use_container_width=True)
            
            st.markdown("### 📊 Inflation Rate Dynamics")
            if not state_inflation_df.empty:
                if selected_states and 'All India' not in selected_states:
                    filtered_inflation_df = state_inflation_df[state_inflation_df['State'].isin(selected_states)].copy()
                else:
                    all_india_inflation_avg = state_inflation_df.groupby('Date')['Inflation_Rate'].mean().reset_index()
                    all_india_inflation_avg['State'] = 'All India'
                    filtered_inflation_df = all_india_inflation_avg
                
                if not filtered_inflation_df.empty:
                    fig2 = viz.plot_time_series(
                        filtered_inflation_df, 'Date', 'Inflation_Rate', 'State',
                        "Inflation Rate Trend", y_axis_title="Inflation Rate (%)"
                    )
                    st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("📭 No data available for the selected filters.")
    
    with tab2:
        st.markdown("### 🗺️ Geographic Distribution")
        
        if selected_years and not filtered_state_cpi.empty:
            col1, col2 = st.columns([1, 1])
            
            with col1:
                map_year = st.selectbox("📅 Select Year", selected_years, key='map_year')
            with col2:
                map_metric = st.selectbox("📊 Select Metric", ['CPI_Index', 'Inflation_Rate'], key='map_metric')
            
            map_data_all = state_cpi_df[
                (state_cpi_df['Year'] == map_year) &
                (state_cpi_df['Date'] >= start_date) &
                (state_cpi_df['Date'] <= end_date)
            ].copy()
            
            if not map_data_all.empty:
                map_data_all = map_data_all.loc[map_data_all.groupby('State')['Date'].idxmax()]
                
                try:
                    fig6 = viz.plot_choropleth(
                        map_data_all, 'State', map_metric,
                        f"State-wise {map_metric.replace('_', ' ').title()} Distribution - {map_year}"
                    )
                    st.plotly_chart(fig6, use_container_width=True)
                    
                    if selected_states and 'All India' not in selected_states:
                        st.info(f"📍 Selected states: {', '.join(selected_states)}")
                except Exception as e:
                    st.warning(f"⚠️ Map visualization error: {str(e)}")
        
        # State comparisons
        if selected_years and not state_inflation_df.empty:
            st.markdown("### 📊 State Comparisons")
            year_for_comparison = st.selectbox("Select Year for Comparison", selected_years, key='comp_year')
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 🏪 CPI by State")
                state_comparison = processor.get_state_comparison(
                    filtered_state_cpi, year_for_comparison, 'CPI_Index'
                )
                if not state_comparison.empty:
                    fig3 = viz.plot_bar_chart(
                        state_comparison.head(10), 'State', 'CPI_Index',
                        f"Top 10 States - CPI Index ({year_for_comparison})",
                        y_axis_title="CPI Index"
                    )
                    st.plotly_chart(fig3, use_container_width=True)
            
            with col2:
                st.markdown("#### 🔥 Inflation by State")
                inflation_comparison = processor.get_state_comparison(
                    state_inflation_df, year_for_comparison, 'Inflation_Rate'
                )
                if not inflation_comparison.empty:
                    fig4 = viz.plot_bar_chart(
                        inflation_comparison.head(10), 'State', 'Inflation_Rate',
                        f"Top 10 States - Inflation Rate ({year_for_comparison})",
                        y_axis_title="Inflation Rate (%)"
                    )
                    st.plotly_chart(fig4, use_container_width=True)
    
    with tab3:
        st.markdown("### 🌡️ Heat Map Analysis")
        
        # Inflation heatmap
        if not filtered_state_cpi.empty:
            heatmap_data = state_inflation_df[
                (state_inflation_df['Year'].isin(selected_years)) &
                (state_inflation_df['Date'] >= start_date) &
                (state_inflation_df['Date'] <= end_date)
            ].copy()
            
            if selected_states and 'All India' not in selected_states:
                heatmap_data = heatmap_data[heatmap_data['State'].isin(selected_states)]
            
            if not heatmap_data.empty:
                fig5 = viz.plot_heatmap(
                    heatmap_data, 'Year', 'State', 'Inflation_Rate',
                    "Inflation Rate Heatmap (State vs Year)",
                    color_bar_title="Inflation Rate (%)",
                    zmin=5,
                    zmax=8,
                    zmid=6
                )
                st.plotly_chart(fig5, use_container_width=True)
        
        # Product CPI heatmap
        filtered_product_cpi = pd.DataFrame()
        if product_cpi_df is not None and not product_cpi_df.empty:
            filtered_product_cpi = product_cpi_df[
                (product_cpi_df['Year'].isin(selected_years)) &
                (product_cpi_df['Date'] >= start_date) &
                (product_cpi_df['Date'] <= end_date)
            ].copy()
        
        if not filtered_product_cpi.empty:
            st.markdown("### 🛒 Product-wise CPI Analysis")
            product_cpi_pivot = filtered_product_cpi.groupby(['Product', 'Year'])['CPI_Index'].mean().reset_index()
            if not product_cpi_pivot.empty:
                fig_product = viz.plot_heatmap(
                    product_cpi_pivot, x='Year', y='Product', z='CPI_Index',
                    title="Product CPI Heatmap (Year vs Product)",
                    color_bar_title="CPI Index"
                )
                st.plotly_chart(fig_product, use_container_width=True)
    
    with tab4:
        st.markdown("### 📈 Advanced Analysis")
        
        # Rate of change analysis
        col1, col2 = st.columns([2, 1])
        with col1:
            rate_metric = st.selectbox(
                "Select Metric",
                ['CPI_Index', 'Inflation_Rate'],
                key='rate_metric'
            )
        with col2:
            rate_period = st.slider(
                "Period (months)",
                1, 12, 1,
                key='rate_period'
            )
        
        if not filtered_state_cpi.empty:
            try:
                rate_df = processor.calculate_rate_of_change(
                    filtered_state_cpi.copy(), rate_metric, rate_period
                )
                rate_col = f'{rate_metric}_Rate_of_Change_{rate_period}'
                if rate_col in rate_df.columns:
                    fig_rate = viz.plot_time_series(
                        rate_df, 'Date', rate_col, 'State',
                        f'{rate_metric} Rate of Change ({rate_period} months)',
                        y_axis_title="Rate of Change (%)"
                    )
                    st.plotly_chart(fig_rate, use_container_width=True)
            except Exception as e:
                st.warning(f"⚠️ Unable to calculate: {str(e)}")
        
        # Raw data table
        with st.expander("📋 View Raw Data", expanded=False):
            st.dataframe(filtered_state_cpi, use_container_width=True)

# ===== UPI DASHBOARD =====
elif dashboard_type == "UPI Analysis":
    st.markdown("## 💳 UPI Transaction Analysis")
    st.markdown("Explore digital payment trends, transaction volumes, and growth patterns")
    
    filtered_state_upi = pd.DataFrame()
    if state_upi_df is not None and not state_upi_df.empty:
        filtered_state_upi = state_upi_df[
            (state_upi_df['Year'].isin(selected_years)) &
            (state_upi_df['Date'] >= start_date) &
            (state_upi_df['Date'] <= end_date)
        ].copy()
        
        if selected_states:
            if 'All India' in selected_states:
                all_states_data = filtered_state_upi.copy()
                if not all_states_data.empty:
                    all_india_avg = all_states_data.groupby('Date').agg({
                        'Transaction_Volume_Millions': 'mean',
                        'Transaction_Value_Billions': 'mean',
                        'Growth_Rate': 'mean' if 'Growth_Rate' in all_states_data.columns else 'first',
                        'Year': 'first',
                        'Month': 'first'
                    }).reset_index()
                    all_india_avg['State'] = 'All India'
                    
                    if len(selected_states) == 1:
                        filtered_state_upi = all_india_avg
                    else:
                        other_states = [s for s in selected_states if s != 'All India']
                        other_states_data = filtered_state_upi[filtered_state_upi['State'].isin(other_states)]
                        filtered_state_upi = pd.concat([all_india_avg, other_states_data], ignore_index=True)
            else:
                filtered_state_upi = filtered_state_upi[filtered_state_upi['State'].isin(selected_states)]
    
    if not filtered_state_upi.empty:
        # Key Metrics with icons
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            latest_volume = filtered_state_upi['Transaction_Volume_Millions'].iloc[-1]
            st.metric(
                "📊 Transaction Volume",
                f"{latest_volume:,.0f}M" if pd.notna(latest_volume) else "N/A",
                help="Total number of UPI transactions (in millions)"
            )
        
        with col2:
            latest_value = filtered_state_upi['Transaction_Value_Billions'].iloc[-1]
            st.metric(
                "💰 Transaction Value",
                f"₹{latest_value:,.0f}B" if pd.notna(latest_value) else "N/A",
                help="Total transaction value (in billions)"
            )
        
        with col3:
            if 'Growth_Rate' in filtered_state_upi.columns:
                growth = filtered_state_upi['Growth_Rate'].iloc[-1]
                st.metric(
                    "📈 Growth Rate",
                    f"{growth:.2f}%" if pd.notna(growth) else "N/A",
                    delta=f"{growth:.2f}%" if pd.notna(growth) else None,
                    help="Month-over-month growth rate"
                )
        
        with col4:
            total_transactions = filtered_state_upi['Transaction_Volume_Millions'].sum()
            st.metric(
                "🎯 Total Transactions",
                f"{total_transactions:,.0f}M" if pd.notna(total_transactions) else "N/A",
                help="Cumulative transaction volume"
            )
        
        st.markdown("---")
        
        # Tabbed UPI interface
        tab1, tab2, tab3 = st.tabs(["📊 Transaction Trends", "🗺️ Geographic Analysis", "📋 Detailed Data"])
        
        with tab1:
            st.markdown("### 📈 Transaction Volume Trend")
            if not filtered_state_upi['Transaction_Volume_Millions'].dropna().empty:
                fig7 = viz.plot_time_series(
                    filtered_state_upi, 'Date', 'Transaction_Volume_Millions', 'State',
                    "UPI Transaction Volume Over Time", y_axis_title="Volume (Millions)"
                )
                st.plotly_chart(fig7, use_container_width=True)
            else:
                st.info("📭 No transaction volume data available")
            
            st.markdown("### 💰 Transaction Value Trend")
            fig8 = viz.plot_time_series(
                filtered_state_upi, 'Date', 'Transaction_Value_Billions', 'State',
                "UPI Transaction Value Over Time", y_axis_title="Value (Billions ₹)"
            )
            st.plotly_chart(fig8, use_container_width=True)
            
            if 'Growth_Rate' in filtered_state_upi.columns:
                st.markdown("### 📊 Growth Rate Analysis")
                fig9 = viz.plot_time_series(
                    filtered_state_upi, 'Date', 'Growth_Rate', 'State',
                    "UPI Growth Rate Dynamics", y_axis_title="Growth Rate (%)"
                )
                st.plotly_chart(fig9, use_container_width=True)
        
        with tab2:
            st.markdown("### 🗺️ State-wise UPI Distribution")
            map_data_upi = filtered_state_upi.loc[filtered_state_upi.groupby('State')['Date'].idxmax()]
            if not map_data_upi.empty:
                try:
                    fig_upi_map = viz.plot_choropleth(
                        map_data_upi, 'State', 'Transaction_Volume_Millions',
                        "State-wise UPI Transaction Volume Distribution"
                    )
                    st.plotly_chart(fig_upi_map, use_container_width=True)
                except Exception as e:
                    st.warning(f"⚠️ Map visualization error: {str(e)}")
            
            # Top performing states
            st.markdown("### 🏆 Top Performing States")
            top_states = filtered_state_upi.groupby('State')['Transaction_Volume_Millions'].sum().sort_values(ascending=False).head(10)
            if not top_states.empty:
                fig_top = px.bar(
                    x=top_states.values,
                    y=top_states.index,
                    orientation='h',
                    title="Top 10 States by Transaction Volume",
                    labels={'x': 'Volume (Millions)', 'y': 'State'},
                    color=top_states.values,
                    color_continuous_scale='Blues'
                )
                fig_top.update_layout(showlegend=False, height=500)
                st.plotly_chart(fig_top, use_container_width=True)
        
        with tab3:
            # Summary statistics
            st.markdown("### 📊 Summary Statistics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**📈 Volume Stats**")
                st.write(f"Mean: {filtered_state_upi['Transaction_Volume_Millions'].mean():.2f}M")
                st.write(f"Median: {filtered_state_upi['Transaction_Volume_Millions'].median():.2f}M")
                st.write(f"Std Dev: {filtered_state_upi['Transaction_Volume_Millions'].std():.2f}M")
            
            with col2:
                st.markdown("**💰 Value Stats**")
                st.write(f"Mean: ₹{filtered_state_upi['Transaction_Value_Billions'].mean():.2f}B")
                st.write(f"Median: ₹{filtered_state_upi['Transaction_Value_Billions'].median():.2f}B")
                st.write(f"Std Dev: ₹{filtered_state_upi['Transaction_Value_Billions'].std():.2f}B")
            
            with col3:
                if 'Growth_Rate' in filtered_state_upi.columns:
                    st.markdown("**📈 Growth Stats**")
                    st.write(f"Mean: {filtered_state_upi['Growth_Rate'].mean():.2f}%")
                    st.write(f"Max: {filtered_state_upi['Growth_Rate'].max():.2f}%")
                    st.write(f"Min: {filtered_state_upi['Growth_Rate'].min():.2f}%")
            
            with st.expander("📋 View Complete Dataset", expanded=False):
                st.dataframe(filtered_state_upi, use_container_width=True)
    else:
        st.warning("⚠️ No UPI data available for the selected filters.")

# ===== PREDICTIONS DASHBOARD =====
elif dashboard_type == "Predictions":
    st.markdown("## 🔮 Future Predictions & Analysis")
    st.markdown("Forecast economic indicators and analyze future trends")
    
    # Prediction type selector with cards
    st.markdown("### 🎯 Select Analysis Type")
    
    col1, col2 = st.columns(2)
    with col1:
        pred_card1 = st.container()
        with pred_card1:
            if st.button("📈 CPI Forecast", use_container_width=True):
                st.session_state.pred_type = "CPI Forecast"
            if st.button("💰 Income vs Cost Analysis", use_container_width=True):
                st.session_state.pred_type = "Income vs Cost of Living Analysis"
    
    with col2:
        pred_card2 = st.container()
        with pred_card2:
            if st.button("💳 UPI Forecast", use_container_width=True):
                st.session_state.pred_type = "UPI Forecast"
            if st.button("🎯 Economic Suitability", use_container_width=True):
                st.session_state.pred_type = "Future Economic Suitability Analysis"
    
    # Initialize session state
    if 'pred_type' not in st.session_state:
        st.session_state.pred_type = "CPI Forecast"
    
    prediction_type = st.session_state.pred_type
    
    st.markdown("---")
    st.markdown(f"### 📊 {prediction_type}")
    
    forecast_months = st.slider(
        "🕐 Forecast Period (months)",
        12, 60, 60,
        help="Select the number of months to forecast"
    )
    
    if prediction_type == "CPI Forecast":
        if not cpi_df.empty:
            india_data = cpi_df[cpi_df['State'] == 'All India'].copy()
            
            if not india_data.empty and 'CPI_Index' in india_data.columns:
                with st.spinner('🔄 Generating forecast...'):
                    try:
                        predictor = Predictor(india_data, 'Date', ['CPI_Index'])
                        forecast_df = predictor.advanced_forecast(periods=forecast_months)
                        
                        if not forecast_df.empty:
                            fig10 = px.line(
                                forecast_df, x='Date', y='CPI_Index', color='Type',
                                title="CPI Index Forecast - Historical vs Predicted",
                                color_discrete_map={'Historical': '#667eea', 'Forecast': '#f59e0b'}
                            )
                            fig10.update_layout(template='plotly_white', height=600)
                            st.plotly_chart(fig10, use_container_width=True)
                            
                            # Insights
                            forecast_only = forecast_df[forecast_df['Type'] == 'Forecast']
                            if not forecast_only.empty:
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("🎯 Forecast Start", forecast_only['CPI_Index'].iloc[0].round(2))
                                with col2:
                                    st.metric("🎯 Forecast End", forecast_only['CPI_Index'].iloc[-1].round(2))
                                with col3:
                                    change = ((forecast_only['CPI_Index'].iloc[-1] - forecast_only['CPI_Index'].iloc[0]) / forecast_only['CPI_Index'].iloc[0] * 100)
                                    st.metric("📈 Projected Change", f"{change:.2f}%")
                            
                            with st.expander("📊 View Forecast Data", expanded=False):
                                forecast_table = forecast_only.copy()
                                forecast_table['Year'] = pd.to_datetime(forecast_table['Date']).dt.year
                                forecast_table['Month'] = pd.to_datetime(forecast_table['Date']).dt.strftime('%B')
                                st.dataframe(forecast_table[['Year', 'Month', 'CPI_Index']], use_container_width=True)
                    except Exception as e:
                        st.error(f"❌ Error generating forecast: {str(e)}")
    
    elif prediction_type == "UPI Forecast":
        if upi_df is not None and not upi_df.empty:
            india_upi = upi_df[upi_df['State'] == 'All India'].copy()
            
            if not india_upi.empty:
                with st.spinner('🔄 Generating UPI forecast...'):
                    try:
                        predictor = Predictor(india_upi, 'Date', ['Transaction_Volume_Millions'])
                        forecast_df = predictor.advanced_forecast(periods=forecast_months)
                        
                        if not forecast_df.empty:
                            fig11 = px.line(
                                forecast_df, x='Date', y='Transaction_Volume_Millions', color='Type',
                                title="UPI Transaction Volume Forecast",
                                color_discrete_map={'Historical': '#667eea', 'Forecast': '#f59e0b'}
                            )
                            fig11.update_layout(template='plotly_white', height=600)
                            st.plotly_chart(fig11, use_container_width=True)
                            
                            # Insights
                            forecast_only = forecast_df[forecast_df['Type'] == 'Forecast']
                            if not forecast_only.empty:
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("🎯 Forecast Start", f"{forecast_only['Transaction_Volume_Millions'].iloc[0]:,.0f}M")
                                with col2:
                                    st.metric("🎯 Forecast End", f"{forecast_only['Transaction_Volume_Millions'].iloc[-1]:,.0f}M")
                                with col3:
                                    growth = ((forecast_only['Transaction_Volume_Millions'].iloc[-1] - forecast_only['Transaction_Volume_Millions'].iloc[0]) / forecast_only['Transaction_Volume_Millions'].iloc[0] * 100)
                                    st.metric("📈 Projected Growth", f"{growth:.2f}%")
                            
                            with st.expander("📊 View Forecast Data", expanded=False):
                                forecast_table = forecast_only.copy()
                                forecast_table['Year'] = pd.to_datetime(forecast_table['Date']).dt.year
                                forecast_table['Month'] = pd.to_datetime(forecast_table['Date']).dt.strftime('%B')
                                st.dataframe(forecast_table[['Year', 'Month', 'Transaction_Volume_Millions']], use_container_width=True)
                    except Exception as e:
                        st.error(f"❌ Error generating forecast: {str(e)}")
    
    elif prediction_type == "Income vs Cost of Living Analysis":
        if state_cpi_df is not None and not state_cpi_df.empty:
            with st.spinner('📊 Analyzing income vs cost of living...'):
                try:
                    income_predictor = Predictor(pd.DataFrame(), 'Date', [])
                    analysis_df = income_predictor.analyze_income_vs_cost_of_living(state_cpi_df)
                    
                    if not analysis_df.empty:
                        agg_df = analysis_df.groupby('State').agg({
                            'CPI_Index': 'mean',
                            'Average_Income': 'first',
                            'Income_to_Cost_Ratio': 'mean'
                        }).reset_index().sort_values('Income_to_Cost_Ratio', ascending=False)
                        
                        # Top 15 states
                        fig_income = px.bar(
                            agg_df.head(15), x='State', y='Income_to_Cost_Ratio',
                            title="Top 15 States by Income to Cost Ratio",
                            color='Income_to_Cost_Ratio',
                            color_continuous_scale='Greens',
                            labels={'Income_to_Cost_Ratio': 'Ratio'}
                        )
                        fig_income.update_layout(height=600)
                        st.plotly_chart(fig_income, use_container_width=True)
                        
                        with st.expander("📋 View Complete Analysis", expanded=False):
                            st.dataframe(agg_df, use_container_width=True)
                except Exception as e:
                    st.error(f"❌ Error in analysis: {str(e)}")
    
    elif prediction_type == "Future Economic Suitability Analysis":
        if state_cpi_df is not None and not state_cpi_df.empty:
            render_enhanced_lifestyle_analysis(
                state_cpi_df, state_upi_df, product_cpi_df,
                pd.DataFrame(), pd.DataFrame(), forecast_months
            )

# Enhanced Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; padding: 2rem 0; background: white; border-radius: 16px; margin-top: 2rem;'>
        <p style='color: #6b7280; font-size: 0.9rem; margin-bottom: 0.5rem;'>
            📊 <strong>Data Sources:</strong> Ministry of Statistics & Programme Implementation (MOSPI) | National Payments Corporation of India (NPCI)
        </p>
        <p style='color: #9ca3af; font-size: 0.85rem; margin-bottom: 0.5rem;'>
            Base Year: 2012=100 | Updated: October 2025
        </p>
        <p style='color: #6b7280; font-size: 0.9rem; font-weight: 600;'>
            🎓 BDA Mini Project | Built with ❤️ using Streamlit & Plotly
        </p>
    </div>
""", unsafe_allow_html=True)
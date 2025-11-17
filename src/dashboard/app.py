import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import os

# Set page config
st.set_page_config(
    page_title="HH Jobs Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# Title
st.title("HH Jobs Analytics Dashboard 📊")

@st.cache_data
def load_data():
    """Load the vacancies data from parquet file"""
    try:
        df = pd.read_parquet('data/processed/vacancies.parquet')
        # Convert published_at to datetime if it's not already
        if 'published_at' in df.columns:
            df['published_at'] = pd.to_datetime(df['published_at'])
        return df
    except FileNotFoundError:
        st.error("Data file 'data/processed/vacancies.parquet' not found!")
        return pd.DataFrame()

# Load data
df = load_data()

# Initialize session state for data refresh
if 'last_updated' not in st.session_state:
    st.session_state.last_updated = datetime.now()

# Sidebar filters
st.sidebar.header("Filters")

# Refresh button
if st.sidebar.button("🔄 Refresh Data"):
    # Clear cache to force reload
    load_data.clear()
    df = load_data()
    st.session_state.last_updated = datetime.now()
    st.sidebar.success("Data refreshed!")

# Only show filters if data exists
if not df.empty:
    # Date range filter
    min_date = df['published_at'].min().date()
    max_date = df['published_at'].max().date()
    date_range = st.sidebar.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # If only one date selected, create a range
    if len(date_range) == 1:
        date_from = date_range[0]
        date_to = date_range[0]
    else:
        date_from, date_to = date_range

    # Area filter (using 'area' column instead of 'region')
    area_options = ['All'] + sorted(df['area'].dropna().unique().tolist())
    selected_area = st.sidebar.selectbox("Area", options=area_options, index=0)
    
    # Keyword filter
    keyword = st.sidebar.text_input("Keyword in job title", value="")
    
    # Apply filters
    filtered_df = df.copy()
    filtered_df = filtered_df[(filtered_df['published_at'].dt.date >= date_from) & 
                              (filtered_df['published_at'].dt.date <= date_to)]
    
    if selected_area != 'All':
        filtered_df = filtered_df[filtered_df['area'] == selected_area]
    
    if keyword:
        filtered_df = filtered_df[filtered_df['title'].str.contains(keyword, case=False, na=False)]

    # Calculate KPIs on filtered data
    total_vacancies = len(filtered_df)
    
    # Calculate median salary from salary_from_normalized or salary_from
    salary_col = 'salary_from_normalized' if 'salary_from_normalized' in filtered_df.columns else 'salary_from'
    median_salary = filtered_df[salary_col].median() if salary_col in filtered_df.columns else 0
    
    today = datetime.now().date()
    vacancies_today = len(filtered_df[filtered_df['published_at'].dt.date == today])

    # Display KPIs
    st.subheader("Key Performance Indicators")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label="Total Vacancies", value=f"{total_vacancies:,}")
    
    with col2:
        st.metric(label="Median Salary", value=f"{median_salary:,.0f}" if median_salary > 0 else "N/A")
    
    with col3:
        st.metric(label="Vacancies Today", value=vacancies_today)

    # Create tabs for different visualizations
    tab1, tab2, tab3 = st.tabs(["Salary Distribution", "Top Skills", "Vacancies Over Time"])
    
    with tab1:
        # Using salary_from_normalized or salary_from for histogram
        salary_col = 'salary_from_normalized' if 'salary_from_normalized' in filtered_df.columns else 'salary_from'
        if salary_col in filtered_df.columns and not filtered_df.empty:
            # Remove null values for the histogram
            salary_data = filtered_df[salary_col].dropna()
            if not salary_data.empty:
                fig_salary = px.histogram(
                    salary_data,
                    x=salary_col,
                    nbins=50,
                    title="Salary Distribution",
                    labels={salary_col: 'Salary', 'count': 'Count'}
                )
                fig_salary.update_layout(xaxis_title="Salary", yaxis_title="Count")
                st.plotly_chart(fig_salary, use_container_width=True)
            else:
                st.write("No salary data available to display.")
        else:
            st.write("No salary data available to display.")

    with tab2:
        if 'skills_normalized' in filtered_df.columns and not filtered_df.empty:
            # Explode the skills_normalized column if it's an array
            skills_df = filtered_df.explode('skills_normalized')
            
            # Filter out null values and empty strings, then count top skills
            skills_counts = skills_df['skills_normalized'].dropna().replace('', pd.NA).value_counts().head(10)
            
            if not skills_counts.empty:
                fig_skills = px.bar(
                    skills_counts,
                    x=skills_counts.values,
                    y=skills_counts.index,
                    orientation='h',
                    title="Top 10 Skills",
                    labels={'y': 'Skill', 'x': 'Count'}
                )
                fig_skills.update_layout(xaxis_title="Count", yaxis_title="Skill")
                st.plotly_chart(fig_skills, use_container_width=True)
            else:
                st.write("No skills data available to display.")
        else:
            st.write("No skills data available to display.")

    with tab3:
        # Group by date and count vacancies
        daily_counts = filtered_df.groupby(filtered_df['published_at'].dt.date).size().reset_index(name='count')
        
        if not daily_counts.empty:
            fig_time = px.line(
                daily_counts,
                x='published_at',
                y='count',
                title="Vacancies Over Time",
                labels={'count': 'Number of Vacancies', 'published_at': 'Date'}
            )
            fig_time.update_layout(xaxis_title="Date", yaxis_title="Number of Vacancies")
            st.plotly_chart(fig_time, use_container_width=True)
        else:
            st.write("No time series data available to display.")

    # Show raw data if needed
    st.subheader("Raw Data")
    # Display a subset of columns for better readability
    display_columns = ['vacancy_id', 'title', 'employer', 'area', 'salary_from_normalized', 
                       'salary_to_normalized', 'published_at', 'skills_normalized']
    available_columns = [col for col in display_columns if col in filtered_df.columns]
    st.dataframe(filtered_df[available_columns])
    
else:
    st.warning("No data available to display. Please ensure 'data/processed/vacancies.parquet' exists and contains data.")
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import os
import subprocess
import sys

# Add project root to sys.path to allow imports from src
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Set page config
st.set_page_config(
    page_title="HH Jobs Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# Title
st.title("HH Jobs Analytics Dashboard 📊")

# --- Data Pipeline Control ---
st.sidebar.header("Управление пайплайном")

# Scraper controls
st.sidebar.subheader("1. Сбор данных (Scrape)")
search_query = st.sidebar.text_input("Поисковый запрос", value="Data Engineer")
search_area = st.sidebar.text_input("Регион", value="Москва")
max_pages = st.sidebar.number_input("Макс. страниц", min_value=1, max_value=100, value=5)

run_scraper = st.sidebar.button("🚀 Запустить сбор")

# Transformer controls
st.sidebar.subheader("2. Трансформация данных (Transform)")
run_transformer = st.sidebar.button("✨ Запустить трансформацию")

# Placeholder for process output
output_expander = st.expander("Логи выполнения", expanded=False)
output_placeholder = output_expander.empty()

def run_process(command):
    """Runs a shell command and streams its output to a Streamlit placeholder."""
    output_placeholder.info(f"Запуск команды: `{' '.join(command)}`")
    log_output = ""
    
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding='utf-8',
        errors='replace'
    )
    
    # Stream output in real-time
    while True:
        line = process.stdout.readline()
        if not line:
            break
        log_output += line
        output_placeholder.code(log_output)
    
    process.wait()
    
    if process.returncode == 0:
        output_placeholder.success("Процесс успешно завершен!")
    else:
        output_placeholder.error(f"Процесс завершился с ошибкой (код: {process.returncode}).")

# Handle button clicks
if run_scraper:
    output_expander.expanded = True
    scraper_command = [
        sys.executable,  # Use the same python interpreter that runs streamlit
        "-m", "src.scraper.hh_scraper",
        "--search", search_query,
        "--area", search_area,
        "--max_pages", str(max_pages)
    ]
    run_process(scraper_command)

if run_transformer:
    output_expander.expanded = True
    transformer_command = [
        sys.executable,
        "-m", "src.etl.transform"
    ]
    run_process(transformer_command)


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
        st.error("Файл с данными 'data/processed/vacancies.parquet' не найден!")
        return pd.DataFrame()

# Load data
df = load_data()

# Initialize session state for data refresh
if 'last_updated' not in st.session_state:
    st.session_state.last_updated = datetime.now()

# Sidebar filters
st.sidebar.header("Фильтры")

# Refresh button
if st.sidebar.button("🔄 Обновить данные"):
    # Clear cache to force reload
    load_data.clear()
    df = load_data()
    st.session_state.last_updated = datetime.now()
    st.sidebar.success("Данные обновлены!")

# Only show filters if data exists
if not df.empty:
    # Date range filter
    min_date = df['published_at'].min().date()
    max_date = df['published_at'].max().date()
    date_range = st.sidebar.date_input(
        "Диапазон дат",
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
    area_options = ['Все'] + sorted(df['area'].dropna().unique().tolist())
    selected_area = st.sidebar.selectbox("Регион", options=area_options, index=0)
    
    # Keyword filter
    keyword = st.sidebar.text_input("Ключевое слово в названии", value="")
    
    # Apply filters
    filtered_df = df.copy()
    filtered_df = filtered_df[(filtered_df['published_at'].dt.date >= date_from) & 
                              (filtered_df['published_at'].dt.date <= date_to)]
    
    if selected_area != 'Все':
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
    st.subheader("Ключевые показатели")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label="Всего вакансий", value=f"{total_vacancies:,}")
    
    with col2:
        st.metric(label="Медианная зарплата", value=f"{median_salary:,.0f}" if median_salary > 0 else "N/A")
    
    with col3:
        st.metric(label="Вакансий сегодня", value=vacancies_today)

    # Create tabs for different visualizations
    tab1, tab2, tab3 = st.tabs(["Распределение зарплат", "Топ навыков", "Динамика вакансий"])
    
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
                    title="Распределение зарплат",
                    labels={salary_col: 'Зарплата', 'count': 'Количество'}
                )
                fig_salary.update_layout(xaxis_title="Зарплата", yaxis_title="Количество")
                st.plotly_chart(fig_salary, use_container_width=True)
            else:
                st.write("Нет данных о зарплате для отображения.")
        else:
            st.write("Нет данных о зарплате для отображения.")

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
                    title="Топ 10 навыков",
                    labels={'y': 'Навык', 'x': 'Количество'}
                )
                fig_skills.update_layout(xaxis_title="Количество", yaxis_title="Навык")
                st.plotly_chart(fig_skills, use_container_width=True)
            else:
                st.write("Нет данных о навыках для отображения.")
        else:
            st.write("Нет данных о навыках для отображения.")

    with tab3:
        # Group by date and count vacancies
        daily_counts = filtered_df.groupby(filtered_df['published_at'].dt.date).size().reset_index(name='count')
        
        if not daily_counts.empty:
            fig_time = px.line(
                daily_counts,
                x='published_at',
                y='count',
                title="Динамика вакансий по дням",
                labels={'count': 'Количество вакансий', 'published_at': 'Дата'}
            )
            fig_time.update_layout(xaxis_title="Дата", yaxis_title="Количество вакансий")
            st.plotly_chart(fig_time, use_container_width=True)
        else:
            st.write("Нет данных для отображения временного ряда.")

    # Show raw data if needed
    st.subheader("Исходные данные")
    # Display a subset of columns for better readability
    display_columns = ['vacancy_id', 'title', 'employer', 'area', 'salary_from_normalized', 
                       'salary_to_normalized', 'published_at', 'skills_normalized']
    available_columns = [col for col in display_columns if col in filtered_df.columns]
    st.dataframe(filtered_df[available_columns])
    
else:
    st.warning("Нет данных для отображения. Убедитесь, что файл 'data/processed/vacancies.parquet' существует и содержит данные.")
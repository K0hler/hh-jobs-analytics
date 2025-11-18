# HH Jobs Analytics Airflow DAG

## Overview

This DAG orchestrates the complete HH Jobs Analytics pipeline:
1. **scraper**: Scrapes job listings from HH.ru API
2. **transform**: Transforms raw data into processed format
3. **load**: Loads processed data into the database
4. **notify**: Sends completion notification

## DAG Configuration

- **DAG ID**: `hh_jobs_analytics_pipeline`
- **Schedule**: Daily at midnight (`@daily`)
- **Start Date**: 2024-01-01
- **Tags**: `['etl', 'hr-analytics', 'jobs', 'hh-ru']`

## Tasks

### 1. run_scraper
- Scrapes job vacancies from HH.ru API
- Parameters:
  - Search term: `Python`
  - Area: `Moscow`
  - Max pages: `5`
- Output: NDJSON files in `data/raw/` directory

### 2. run_transform
- Transforms raw NDJSON data to processed Parquet format
- Input: `data/raw/`
- Output: `data/processed/vacancies.parquet`

### 3. run_load_to_db
- Loads processed data into the database
- Input: `data/processed/`

### 4. send_completion_notification
- Sends completion notification with job statistics

## Dependencies

- `python=3.12`
- `apache-airflow>=2.7.0`
- All other project dependencies

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Initialize Airflow Database**:
   ```bash
   # Set AIRFLOW_HOME environment variable
   export AIRFLOW_HOME=~/airflow  # or set it in your environment

   # Initialize the database
   airflow db init
   ```

3. **Verify DAG**:
   ```bash
   # List DAGs
   airflow dags list

   # Check specific DAG
   airflow dags show hh_jobs_analytics_pipeline

   # Test specific task
   airflow tasks test hh_jobs_analytics_pipeline data_pipeline.run_scraper
   ```

## Configuration Files

The DAG uses the following configuration:
- `SCRAPER_SEARCH_TERM`: Search term for job scraping (default: 'Python')
- `SCRAPER_AREA`: Area for job scraping (default: 'Moscow')
- `SCRAPER_MAX_PAGES`: Max pages to scrape (default: 5)
- `TRANSFORM_INPUT_DIR`: Input directory for transformer (default: 'data/raw')
- `TRANSFORM_OUTPUT_PATH`: Output path for transformer (default: 'data/processed/vacancies.parquet')
- `LOAD_DATA_DIR`: Directory for loader (default: 'data/processed')

## Customization

To customize the DAG:
1. Modify the constants in the DAG file
2. Adjust the default arguments like schedule and email settings
3. Add additional task-specific configurations

## Error Handling

- Each task has proper error handling and logging
- Failed tasks will retry up to 2 times with a 5-minute delay
- Notifications will be sent on failures
- XCom is used to pass data between tasks
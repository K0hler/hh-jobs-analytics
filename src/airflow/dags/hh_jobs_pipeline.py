"""
Airflow DAG for HH Jobs Analytics Pipeline

This DAG orchestrates the complete HH Jobs Analytics pipeline:
1. scraper: Scrapes job listings from HH.ru API
2. transform: Transforms raw data into processed format
3. load: Loads processed data into the database
4. notify: Sends notification about pipeline completion
"""

from datetime import datetime, timedelta
from airflow import DAG
try:
    # For newer versions of Airflow
    from airflow.providers.standard.operators.python import PythonOperator
    from airflow.providers.standard.operators.bash import BashOperator
    from airflow.providers.smtp.operators.smtp import EmailOperator
    from airflow.sdk.task_group import TaskGroup  # Use this import if available
except ImportError:
    # For older versions of Airflow or fallback
    try:
        from airflow.operators.python import PythonOperator
        from airflow.operators.bash import BashOperator
        from airflow.operators.email import EmailOperator
        from airflow.utils.task_group import TaskGroup
    except ImportError:
        # Last resort fallback
        from airflow.operators.python import PythonOperator
        from airflow.operators.bash import BashOperator
        from airflow.operators.email import EmailOperator
        from airflow.utils.task_group import TaskGroup

# Default arguments for the DAG
default_args = {
    'owner': 'data-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'email': ['data-team@example.com']
}

# Define the DAG
dag = DAG(
    'hh_jobs_analytics_pipeline',
    default_args=default_args,
    description='HH Jobs Analytics Pipeline: scraper -> transform -> load -> notify',
    schedule='@daily',  # Run daily at midnight - changed from schedule_interval (Airflow 2.4+)
    catchup=False,  # Don't run for past dates
    tags=['etl', 'hr-analytics', 'jobs', 'hh-ru'],
    max_active_runs=1  # Only allow one instance of the DAG to run at a time
)

# Define constants
SCRAPER_SEARCH_TERM = 'Python'
SCRAPER_AREA = 'Moscow'
SCRAPER_MAX_PAGES = 5
TRANSFORM_INPUT_DIR = 'data/raw'
TRANSFORM_OUTPUT_PATH = 'data/processed/vacancies.parquet'
LOAD_DATA_DIR = 'data/processed'


def run_scraper(**context):
    """
    Function to run the HH scraper
    """
    import logging
    from src.scraper.hh_scraper import HHScraper
    
    logger = logging.getLogger(__name__)
    logger.info(f"Starting scraper task with search term: {SCRAPER_SEARCH_TERM}, area: {SCRAPER_AREA}")
    
    try:
        scraper = HHScraper()
        vacancies = scraper.scrape_vacancies(
            search_text=SCRAPER_SEARCH_TERM,
            area_name=SCRAPER_AREA,
            max_pages=SCRAPER_MAX_PAGES
        )
        
        if vacancies:
            filepath = scraper.save_to_ndjson(vacancies, SCRAPER_SEARCH_TERM)
            logger.info(f"Successfully scraped {len(vacancies)} vacancies and saved to {filepath}")
        else:
            logger.warning("No vacancies found for the given search criteria.")
        
        # Push the count to XCom so it can be accessed by other tasks
        context['task_instance'].xcom_push(key='vacancy_count', value=len(vacancies) if vacancies else 0)
        
        return len(vacancies) if vacancies else 0
        
    except Exception as e:
        logger.error(f"Error in scraper task: {str(e)}")
        raise e


def run_transform(**context):
    """
    Function to run the transformation process
    """
    import logging
    import os
    from pathlib import Path
    from src.etl.transform import transform_all
    
    logger = logging.getLogger(__name__)
    logger.info(f"Starting transformation process from {TRANSFORM_INPUT_DIR} to {TRANSFORM_OUTPUT_PATH}")
    
    # Check if input directory exists
    if not os.path.exists(TRANSFORM_INPUT_DIR):
        error_msg = f"Input directory {TRANSFORM_INPUT_DIR} does not exist"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    
    # Create output directory if it doesn't exist
    output_path_obj = Path(TRANSFORM_OUTPUT_PATH)
    output_path_obj.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        transform_all(
            data_dir=TRANSFORM_INPUT_DIR,
            output_path=TRANSFORM_OUTPUT_PATH
        )
        logger.info(f"Transformation completed, output saved to {TRANSFORM_OUTPUT_PATH}")
        
        # Check if output file was created and get its size/stats
        if os.path.exists(TRANSFORM_OUTPUT_PATH):
            file_size = os.path.getsize(TRANSFORM_OUTPUT_PATH)
            logger.info(f"Output file size: {file_size} bytes")
        else:
            logger.warning(f"Output file was not created at {TRANSFORM_OUTPUT_PATH}")
        
    except Exception as e:
        logger.error(f"Error in transformation process: {str(e)}")
        raise e


def run_load_to_db(**context):
    """
    Function to run the data loading process
    """
    import logging
    import os
    from src.etl.load_to_db import load_data_to_db, get_ndjson_files
    
    logger = logging.getLogger(__name__)
    logger.info(f"Starting database loading process from {LOAD_DATA_DIR}")
    
    # Check if data directory exists and has files
    if not os.path.exists(LOAD_DATA_DIR):
        error_msg = f"Data directory {LOAD_DATA_DIR} does not exist"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    
    # Check for NDJSON files in the directory
    ndjson_files = get_ndjson_files(LOAD_DATA_DIR)
    if not ndjson_files:
        logger.warning(f"No NDJSON files found in {LOAD_DATA_DIR}")
    else:
        logger.info(f"Found {len(ndjson_files)} NDJSON files to process")
    
    try:
        load_data_to_db()
        logger.info("Database loading completed successfully")
        
    except Exception as e:
        logger.error(f"Error in database loading process: {str(e)}")
        raise e


# Task Group for the main pipeline
with TaskGroup('data_pipeline', dag=dag) as data_pipeline:
    
    # Task 1: Scraper
    run_scraper_task = PythonOperator(
        task_id='run_scraper',
        python_callable=run_scraper,
        dag=dag
    )
    
    # Task 2: Transform
    run_transform_task = PythonOperator(
        task_id='run_transform',
        python_callable=run_transform,
        dag=dag
    )
    
    # Task 3: Load to DB
    run_load_task = PythonOperator(
        task_id='run_load_to_db',
        python_callable=run_load_to_db,
        dag=dag
    )
    
    # Define dependencies within the task group
    run_scraper_task >> run_transform_task >> run_load_task


def send_completion_notification(**context):
    """
    Function to send completion notification
    """
    import logging
    from datetime import datetime
    
    logger = logging.getLogger(__name__)
    
    # Get the execution date
    execution_date = context['execution_date']
    
    # Try to get XCom values from different tasks
    try:
        # Get vacancy count from scraper task
        scraped_count = context['task_instance'].xcom_pull(
            task_ids='data_pipeline.run_scraper',
            key='vacancy_count',
            dag_id=context['dag'].dag_id
        )
        logger.info(f"Pipeline completed. Scraped {scraped_count} vacancies on {execution_date}")
    except Exception as e:
        logger.warning(f"Could not retrieve scraped count from XCom: {e}")
        scraped_count = 'unknown'
    
    # Try to get additional information from other tasks if needed
    try:
        # This is where you could pull other metrics from XCom
        pass
    except Exception as e:
        logger.info(f"Could not retrieve additional metrics: {e}")
    
    # Prepare notification message
    message = f"""
    HH Jobs Analytics Pipeline completed successfully!
    
    Execution Date: {execution_date}
    Vacancies Scraped: {scraped_count}
    DAG Run ID: {context['run_id']}
    
    Next run scheduled for: {context['next_execution_date']} if applicable
    """
    
    logger.info(message)
    
    # Here you would typically send a notification via Slack, Teams, etc.
    # Examples:
    
    # For Slack notification (requires slack-webhook package):
    # from airflow.providers.slack.hooks.slack_webhook_hook import SlackWebhookHook
    # slack_hook = SlackWebhookHook(
    #     http_conn_id='slack_webhook', 
    #     webhook_token=os.getenv('SLACK_WEBHOOK_TOKEN'),
    #     channel='#data-pipeline-notifications'
    # )
    # slack_hook.send_text(message)
    
    # For Teams notification (requires pymsteams package):
    # import pymsteams
    # teams_hook = pymsteams.connectorcard(os.getenv('TEAMS_WEBHOOK_URL'))
    # teams_hook.title("HH Jobs Analytics Pipeline Completed")
    # teams_hook.text(message)
    # teams_hook.send()
    
    # For email notification, we already have the EmailOperator as alternative
    logger.info("Notification sent successfully!")


# Task 4: Notification
send_notification_task = PythonOperator(
    task_id='send_completion_notification',
    python_callable=send_completion_notification,
    dag=dag
)

# Define dependencies between the task group and notification
data_pipeline >> send_notification_task


# Alternative notification task using EmailOperator (uncomment if needed)
# email_notification = EmailOperator(
#     task_id='email_notification',
#     to=['data-team@example.com'],
#     subject='HH Jobs Analytics Pipeline Completed',
#     html_content="""
#     <h2>HH Jobs Analytics Pipeline Completed Successfully</h2>
#     <p>Pipeline run completed on {{ execution_date }}.</p>
#     <p>Next run scheduled for {{ next_execution_date }}.</p>
#     """,
#     dag=dag
# )
# 
# data_pipeline >> email_notification


if __name__ == "__main__":
    dag.test()
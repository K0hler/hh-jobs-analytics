@echo off
REM Airflow Setup Script for HH Jobs Analytics

echo Setting up Airflow for HH Jobs Analytics Pipeline...

REM Create required directories
if not exist "%USERPROFILE%\airflow\dags" mkdir "%USERPROFILE%\airflow\dags"
if not exist "%USERPROFILE%\airflow\logs" mkdir "%USERPROFILE%\airflow\logs"

REM Set AIRFLOW_HOME
set AIRFLOW_HOME=%USERPROFILE%\airflow

echo AIRFLOW_HOME is set to: %AIRFLOW_HOME%

REM Initialize the database
echo Initializing Airflow database...
airflow db init

REM Copy the DAG file to the Airflow dags directory
copy "src\airflow\dags\hh_jobs_pipeline.py" "%AIRFLOW_HOME%\dags\hh_jobs_pipeline.py"
if %ERRORLEVEL% EQU 0 (
    echo Copied DAG file to Airflow dags directory
) else (
    echo Error copying DAG file
    exit /b %ERRORLEVEL%
)

echo Airflow setup complete!
echo.
echo To start the Airflow webserver, run:
echo   airflow webserver --port 8080
echo.
echo To start the Airflow scheduler, run in a separate terminal:
echo   airflow scheduler
echo.
echo Then visit http://localhost:8080 to access the Airflow UI.
echo.
echo To test the DAG without starting the webserver, use:
echo   airflow tasks test hh_jobs_analytics_pipeline data_pipeline.run_scraper
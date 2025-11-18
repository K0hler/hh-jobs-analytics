# HH Jobs Analytics Project Context

## Project Overview

HH Jobs Analytics is a data processing project designed for HR analytics, specifically for analyzing job vacancies and salaries from hh.ru. The project focuses on:

- Scraping job listings from hh.ru based on key terms (Python, Data Engineer, MLOps)
- Storing collected data in a database
- Performing analysis including salary distribution, top skills analysis, and other insights
- Visualizing results through an interactive dashboard

The project demonstrates practical skills in data engineering, including web scraping, ETL processes, data cleaning, and analytical presentation through a dashboard.

## Technology Stack

- **Python** - Primary programming language
- **Web Scraping** - Requests for data collection from HH.ru API
- **Database** - PostgreSQL for data storage (with SQLite fallback)
- **Data Processing** - Pandas, NumPy for data transformation
- **Visualization** - Streamlit for interactive dashboard
- **Environment Management** - Conda/Anaconda
- **Version Control** - Git
- **Containerization** - Docker (optional)

## Key Components

### 1. Scraper (`src/scraper/hh_scraper.py`)
- Scrapes job listings from HH.ru API with configurable parameters
- Handles pagination with delays between requests
- Saves results in NDJSON format
- Includes retry logic for network errors

### 2. ETL Pipeline (`src/etl/`)
- **Transform Module** (`transform.py`): Normalizes locations, extracts skills, and processes employment types
- **Load Module** (`load_to_db.py`): Loads data from NDJSON files into PostgreSQL or SQLite database

### 3. Database Layer (`src/db/`)
- SQLAlchemy models for storing job vacancy information
- Schema includes Vacancy, Skill, and VacancySkill (junction table)

### 4. Dashboard (`src/dashboard/app.py`)
- Interactive Streamlit dashboard
- Displays salary distribution, top skills, and vacancies over time
- Provides filtering capabilities

### 5. Database Migrations
- Alembic for database schema migrations
- PostgreSQL configuration with environment variables

## Building and Running

### Prerequisites
- Anaconda or Miniconda installed
- Docker (optional, for PostgreSQL)

### Local Installation (Conda)
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd hh-jobs-analytics
   ```

2. Create conda environment:
   ```bash
   conda env create -f environment.yml
   conda activate hh-jobs-analytics
   ```

3. Install additional dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your database configuration
   ```

5. Initialize database:
   ```bash
   python -m src.db.init_db
   ```

### Running the Pipeline
1. Scrape data:
   ```bash
   python -m src.scraper.hh_scraper --search "Python" --area "Moscow" --max_pages 1
   ```

2. Transform data:
   ```bash
   python -m src.etl.transform
   ```

3. Load data to database:
   ```bash
   python -m src.etl.load_to_db
   ```

4. Run dashboard:
   ```bash
   streamlit run src/dashboard/app.py
   ```

### Docker Installation
1. Build and run services:
   ```bash
   docker-compose -f docker/docker-compose.yml up -d
   ```

2. The application will be available at: http://localhost:8501

3. Run scraper (optional):
   ```bash
   docker-compose -f docker/docker-compose.yml run scraper-worker python src/scraper/hh_scraper.py --search "Python" --area "Moscow" --max_pages 5
   ```

## Data Flow

1. **HH.ru API**: Source of job vacancy data
2. **Scraper Worker**: Collects data with specified parameters
3. **ETL Pipeline**: Processes, transforms, and loads data
4. **PostgreSQL**: Stores processed data in structured format
5. **Data Processing**: Logic for data processing and normalization
6. **Streamlit Dashboard**: Data visualization and analytics

## File Structure

- `data/raw/` - Raw data stored in NDJSON format with date-based filenames
- `data/processed/` - Processed data in Parquet format
- `data/sample/` - Sample data for quick start
- `src/` - Source code organized by components (scraper, etl, db, dashboard)
- `docker/` - Docker configuration files
- `alembic/` - Database migration scripts

## Development Conventions

- Follow PEP 8 for Python code
- Document new functions and classes
- Add tests for new features
- Use meaningful commit messages
- Validate data during ETL process

## Testing

- The project includes pytest for testing
- A test script (`test_transform.py`) is available to verify transformation output

## Key Configuration

Environment variables for database configuration:
- `POSTGRES_HOST` - PostgreSQL host
- `POSTGRES_DB` - Database name
- `POSTGRES_USER` - Database user
- `POSTGRES_PASSWORD` - Database password
- `POSTGRES_PORT` - PostgreSQL port
- `SQLITE_DB_PATH` - SQLite database path (fallback option)

## Architecture Summary

The project follows an ETL (Extract, Transform, Load) architecture:

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────────┐
│   HH.ru     │───▶│   Scraper   │───▶│    ETL      │───▶│   PostgreSQL  │
│   API       │    │   Worker    │    │  Pipeline   │    │   Database    │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────────┘
                                                               │
                                                               │
┌──────────────────────────────────────────────────────────────▼─────────────┐
│                                Dashboard                                    │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │  KPIs: Total Vacancies, Median Salary, Daily Counts                 │   │
│  │  Visualizations: Salary Distribution, Top Skills, Vacancies Over Time│   │
│  └──────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```

The system supports both local (Conda) and containerized (Docker) deployment options, with fallback to SQLite for local development and PostgreSQL for production use.
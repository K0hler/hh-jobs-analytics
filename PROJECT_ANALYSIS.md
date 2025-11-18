# Project Analysis: HH Jobs Analytics

## Overview
The HH Jobs Analytics project is a data engineering solution designed for collecting, processing, and analyzing job vacancy and salary data from hh.ru. Its primary goal is to provide HR analytics, including salary distribution, top skills analysis, and vacancy trends, through an interactive dashboard.

## Key Technologies
- **Programming Language:** Python
- **Web Scraping:** `requests` library for HH.ru API interaction
- **Database:** PostgreSQL (primary), SQLite (fallback)
- **Data Processing:** Pandas, NumPy
- **Visualization:** Streamlit for the interactive dashboard
- **Environment Management:** Conda/Anaconda
- **Version Control:** Git
- **Containerization:** Docker (optional)
- **Database Migrations:** Alembic

## Core Components

### 1. Scraper (`src/scraper/hh_scraper.py`)
- Responsible for extracting job listings from the HH.ru API.
- Supports configurable search parameters (e.g., keywords, area, max pages).
- Implements pagination with delays and retry logic for robustness.
- Stores raw data in NDJSON format.

### 2. ETL Pipeline (`src/etl/`)
- **`transform.py`**: Cleans and normalizes raw data, including location normalization, skill extraction, and processing of employment types. Stores processed data in Parquet format.
- **`load_to_db.py`**: Loads the transformed data into either a PostgreSQL or SQLite database.

### 3. Database Layer (`src/db/`)
- Defines SQLAlchemy models (`models.py`) for the database schema, including `Vacancy`, `Skill`, and `VacancySkill` tables.
- `init_db.py` for initial database setup.

### 4. Dashboard (`src/dashboard/app.py`)
- An interactive Streamlit application that visualizes the analyzed data.
- Displays metrics such as salary distribution, top skills, and vacancies over time.
- Offers filtering capabilities for data exploration.

### 5. Database Migrations (`alembic/`)
- Utilizes Alembic for managing database schema changes, ensuring smooth updates to the database structure.

## Data Flow
The project follows a clear ETL (Extract, Transform, Load) architecture:
1. **Extraction:** Data is scraped from the HH.ru API by the Scraper Worker.
2. **Transformation:** The ETL Pipeline processes and transforms the raw data.
3. **Loading:** Transformed data is loaded into a PostgreSQL database.
4. **Analysis & Visualization:** The Streamlit Dashboard connects to the PostgreSQL database to retrieve and visualize insights.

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

## Setup and Execution

### Prerequisites
- Conda/Miniconda
- Docker (for containerized PostgreSQL)

### Local Development
1. Clone the repository.
2. Create and activate a Conda environment using `environment.yml`.
3. Install additional dependencies from `requirements.txt`.
4. Configure environment variables in `.env` (copy from `.env.example`).
5. Initialize the database using `python -m src.db.init_db`.

### Running the Pipeline Locally
- **Scrape:** `python -m src.scraper.hh_scraper --search "Python" --area "Moscow" --max_pages 1`
- **Transform:** `python -m src.etl.transform`
- **Load to DB:** `python -m src.etl.load_to_db`
- **Run Dashboard:** `streamlit run src/dashboard/app.py`

### Docker Deployment
1. Use `docker-compose -f docker/docker-compose.yml up -d` to build and run services (PostgreSQL, Scraper Worker, Streamlit).
2. The dashboard will be accessible at `http://localhost:8501`.
3. Scraper can be run as a Docker service.

## File Structure Highlights
- `data/raw/`: Raw scraped NDJSON files.
- `data/processed/`: Transformed Parquet files.
- `src/`: Contains all source code, logically separated into `scraper`, `etl`, `db`, and `dashboard` modules.
- `docker/`: Docker-related configuration.
- `alembic/`: Database migration scripts.
- `tests/`: Project tests.

## Development Standards
- Adherence to PEP 8.
- Comprehensive documentation for code.
- Unit testing for new features.
- Descriptive Git commit messages.
- Data validation during ETL.

## Testing
`pytest` is used for testing, with `test_transform.py` as an example for verifying data transformation.

## Configuration
Database connection details are managed via environment variables (e.g., `POSTGRES_HOST`, `POSTGRES_DB`, `SQLITE_DB_PATH`).

# Docker Configuration for HH Jobs Analytics

This directory contains Docker configurations for deploying the HH Jobs Analytics application using containerization.

## Overview

The Docker setup includes:

- **PostgreSQL**: For storing job vacancy data
- **Streamlit App**: Interactive dashboard for data visualization
- **Scraper Worker**: Component for collecting data from HH.ru

## Prerequisites

- Docker Engine (version 18.09 or later)
- Docker Compose (version 1.25.0 or later)

## Quick Start

### 1. Prepare the environment

Make sure you have cloned the repository and are in the project root directory:

```bash
git clone <repository-url>
cd hh-jobs-analytics
```

### 2. Start the services

To start PostgreSQL and Streamlit services (scraper runs manually):

```bash
docker-compose -f docker/docker-compose.yml up -d
```

### 3. Access the applications

- **Streamlit Dashboard**: http://localhost:8501
- **PostgreSQL**: localhost:5432 (database name: hh_jobs, user: postgres, password: postgres)

## Services

### PostgreSQL

- Image: `postgres:13`
- Database: `hh_jobs`
- User: `postgres`
- Password: `postgres`
- Port: `5432`

### Streamlit App

- Port: `8501`
- Mounts: `./data` and `./src` directories
- Depends on PostgreSQL health check

### Scraper Worker

- Runs manually on demand
- Mounts: `./data` and `./src` directories
- Default command: `python src/scraper/hh_scraper.py --search "Python" --area "Moscow" --max_pages 1`

## Running the Scraper

The scraper worker is configured with `restart: "no"` to run manually when needed:

```bash
# Run with default parameters
docker-compose -f docker/docker-compose.yml run scraper-worker

# Run with custom parameters
docker-compose -f docker/docker-compose.yml run scraper-worker python src/scraper/hh_scraper.py --search "Data Engineer" --area "Saint Petersburg" --max_pages 5

# Run to transform and load data to DB
docker-compose -f docker/docker-compose.yml run scraper-worker python -m src.etl.load_to_db
```

## Managing Services

### View logs

```bash
# View logs for all services
docker-compose -f docker/docker-compose.yml logs -f

# View logs for specific service
docker-compose -f docker/docker-compose.yml logs -f streamlit
docker-compose -f docker/docker-compose.yml logs -f postgres
```

### Stop services

```bash
# Stop all services
docker-compose -f docker/docker-compose.yml down

# Stop specific service
docker-compose -f docker/docker-compose.yml stop streamlit
```

### Rebuild containers

```bash
# Rebuild all containers
docker-compose -f docker/docker-compose.yml build

# Rebuild specific container
docker-compose -f docker/docker-compose.yml build streamlit
docker-compose -f docker/docker-compose.yml build scraper-worker
```

## Docker Compose Services

### postgres

- PostgreSQL database for storing job data
- Includes health check to ensure proper startup sequence
- Data is persisted using Docker volumes

### streamlit

- Streamlit-based dashboard for data visualization
- Automatically restarts unless stopped manually
- Connects to PostgreSQL when available
- Shares volume with host for data access

### scraper-worker

- Worker container for scraping data from HH.ru
- Configured with `restart: "no"` to run on-demand
- Shares volumes for data persistence
- Can be run with different parameters for various scraping tasks

## Data Persistence

- PostgreSQL data is stored in a Docker volume: `postgres_data`
- Scraped data is stored in the `./data` directory on the host system
- Both raw and processed data are persisted between container restarts

## Configuration

### Environment Variables

The services use default configurations, but you can override them by creating environment files:

- Create a `.env` file in the project root to override PostgreSQL settings
- The containers read from the same environment values that the Python code expects

### Dockerfile Descriptions

- `Dockerfile.streamlit`: Builds the Streamlit dashboard container
- `Dockerfile.scraper`: Builds the scraper worker container

Both Dockerfiles:

1. Use Python 3.9 slim image as base
2. Install dependencies from `requirements.txt`
3. Copy source code and data directories
4. Set the appropriate default command

## Troubleshooting

### Database Connection Issues

- Ensure PostgreSQL is healthy before other services start
- Check that environment variables match between services
- Verify the database is properly initialized

### Volume Mounting Issues

- Ensure `./data` directory exists on the host system
- Check permissions on the host directories
- Verify the container has appropriate access to mounted volumes

### Application Startup Issues

- Check logs of dependent services first (e.g., PostgreSQL for Streamlit)
- Verify that all required environment variables are set
- Ensure the data schema is properly initialized
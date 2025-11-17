# Docker PostgreSQL Setup

This directory contains the Docker Compose configuration for running PostgreSQL.

## Running the Service

To start the PostgreSQL service, run:

```bash
docker compose -f docker/docker-compose.yml up -d
```

## Connecting to PostgreSQL

After starting the service, you can connect to PostgreSQL using psql:

```bash
psql -h localhost -p 5432 -U postgres -d hh_jobs
```

Replace `postgres` with your username and `hh_jobs` with your database name if different.
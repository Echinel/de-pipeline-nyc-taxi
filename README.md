# NYC Taxi Data Pipeline: CSV to PostgreSQL

A beginner data engineering project. The pipeline downloads a CSV from the web, cleans and transforms it with pandas, and loads it into a PostgreSQL table. Everything runs in Docker.

## What it does

1. **Extract:** downloads NYC yellow taxi trips for January 2021 (about 1.37 million rows)
2. **Transform:** lowercases column names, parses timestamps, drops invalid rows (missing or zero passengers, zero distance or fare, dropoff before pickup), adds `trip_duration_min` and `pickup_date`
3. **Load:** writes the result to PostgreSQL in 100,000-row chunks

## Tech stack

Python, pandas, SQLAlchemy, PostgreSQL 17, Docker, Docker Compose, pgAdmin

## Run it

Requires Docker Desktop.

```bash
docker compose up --build
```

Then connect pgAdmin (or any SQL client) to `localhost`, port `5433`, database `ny_taxi`, user `root`, password `root`. These credentials are for local learning only.

## Project structure

| File | Purpose |
|---|---|
| `ingest_data.py` | The pipeline: download, clean, load |
| `Dockerfile` | Packages the script as an image |
| `docker-compose.yaml` | Starts PostgreSQL and runs the ingest |
| `requirements.txt` | Python dependencies |

## Screenshots

![Ingest finishing](images/ingest.png)
![Data in pgAdmin](images/pgadmin.png)

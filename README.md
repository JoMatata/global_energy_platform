# ⚡ Global Energy Price Data Engineering Platform

A production-grade, end-to-end data engineering project that ingests real energy price data from the U.S. Energy Information Administration (EIA), validates and transforms it, stores it in MongoDB, orchestrates daily runs with Apache Airflow 3, and serves analytics through a Flask dashboard.

---

## Overview

This platform simulates the analytics backend of an energy intelligence startup. It pulls live electricity, petroleum, and natural gas price data from a government API, runs it through a full ETL pipeline with quality checks, and makes it queryable through both a REST API and a browser dashboard.

Built entirely with free and open-source tools. No paid data sources required.

---

## Features

- **Multi-source ingestion** — fetches electricity, petroleum, and natural gas prices from the EIA API v2
- **Transformation layer** — normalises raw API responses into consistent, typed records
- **Validation layer** — catches null fields, type errors, negative prices, and duplicates before writes
- **MongoDB storage** — six collections: raw data, three curated price collections, pipeline runs, and quality check logs
- **Flask dashboard** — browser-accessible UI showing latest prices and pipeline status
- **REST API** — JSON endpoints for prices and pipeline reports
- **Airflow 3 orchestration** — daily DAG with three tasks: ingest → load → report
- **Audit trail** — every pipeline run and quality check is stored for full traceability
- **Upsert logic** — idempotent writes; rerunning the pipeline never creates duplicates

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Package manager | uv |
| Data source | EIA Open Data API v2 |
| Database | MongoDB Atlas (free tier) |
| Orchestration | Apache Airflow 3 |
| Airflow backend | PostgreSQL 15 (Docker) |
| Web framework | Flask 3 |
| Testing | pytest |
| Environment | Linux / WSL2 |
| Containerisation | Docker (PostgreSQL only) |

---

## Project Structure

```
global_energy_platform/
├── app/
│   ├── ingestion/
│   │   └── api_client.py        # EIA API calls (electricity, petroleum, natural gas)
│   ├── transformation/
│   │   └── transformer.py       # Raw → clean record transformation
│   ├── validation/
│   │   └── validator.py         # Data quality checks with audit reports
│   ├── loaders/
│   │   └── mongo_loader.py      # MongoDB connection, upserts, raw saves
│   ├── services/
│   │   ├── pipeline.py          # End-to-end pipeline orchestrator
│   │   └── reporting.py         # Read layer for dashboard and API
│   └── utils/
│       ├── config.py            # Centralised config from environment variables
│       └── logger.py            # Shared logger (terminal + file output)
├── airflow/
│   └── dags/
│       └── energy_pipeline_dag.py   # Daily Airflow DAG
├── flask_app/
│   ├── app.py                   # Flask application factory
│   ├── routes/
│   │   ├── api_routes.py        # /api/prices, /api/report
│   │   └── dashboard_routes.py  # /  (HTML dashboard)
│   └── templates/
│       └── dashboard.html       # Dark-mode analytics dashboard
├── tests/
│   ├── test_transformer.py
│   ├── test_validator.py
│   ├── test_config.py
│   ├── test_api_client.py
│   ├── test_mongo_loader.py
│   └── test_pipeline.py
├── docker-compose.yml           # PostgreSQL for Airflow
├── pyproject.toml               # Dependencies (managed by uv)
├── .env.example                 # Required environment variables (no secrets)
└── README.md
```

---

## Setup

### Prerequisites

- Python 3.10+
- [uv](https://astral.sh/uv) — install with `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Docker Desktop (for PostgreSQL)
- A free [MongoDB Atlas](https://www.mongodb.com/atlas) account
- A free [EIA API key](https://www.eia.gov/opendata/register.php)

### 1. Clone the repository

```bash
git clone https://github.com/JoMatata/global_energy_platform.git
cd global_energy_platform
```

### 2. Create and activate the virtual environment

```bash
uv venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
uv sync
```

### 4. Configure environment variables

Copy the example file and fill in your credentials:

```bash
cp .env.example .env
```

```bash
# .env
MONGODB_URI=mongodb+srv://<user>:<password>@cluster0.xxxxx.mongodb.net/
EIA_API_KEY=your_eia_key_here
DATABASE_NAME=energy_platform
AIRFLOW_HOME=/absolute/path/to/project/airflow
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://airflow:airflow@localhost:5432/airflow
AIRFLOW__CORE__EXECUTOR=LocalExecutor
AIRFLOW__CORE__LOAD_EXAMPLES=False
```

### 5. Start PostgreSQL (for Airflow)

```bash
docker-compose up -d
```

### 6. Initialise Airflow

```bash
export AIRFLOW_HOME=/absolute/path/to/project/airflow
export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://airflow:airflow@localhost:5432/airflow
export AIRFLOW__CORE__EXECUTOR=LocalExecutor
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export PYTHONPATH=/absolute/path/to/project

uv run airflow db migrate
```

---

## Usage

### Run the pipeline manually

```bash
python -c "from app.services.pipeline import run_pipeline; run_pipeline(start='2024-01', end='2024-06')"
```

### Start the Flask dashboard

```bash
python -m flask_app.app
```

Then open:

- `http://localhost:5000` — analytics dashboard
- `http://localhost:5000/api/prices` — latest prices (JSON)
- `http://localhost:5000/api/report` — pipeline run report (JSON)

### Start Airflow (runs daily at 06:00 UTC)

```bash
export AIRFLOW_HOME=/absolute/path/to/project/airflow
export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://airflow:airflow@localhost:5432/airflow
export AIRFLOW__CORE__EXECUTOR=LocalExecutor
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export PYTHONPATH=/absolute/path/to/project

uv run airflow standalone
```

Open `http://localhost:8080`, log in, enable the `energy_pipeline` DAG, and trigger a run.

### Run tests

```bash
uv run pytest tests/ -v
```

---

## MongoDB Collections

| Collection | Contents |
|---|---|
| `raw_api_data` | Untouched API responses — full audit trail |
| `electricity_prices` | Cleaned residential electricity prices by U.S. state |
| `fuel_prices` | Weekly U.S. retail gasoline prices |
| `natural_gas_prices` | Monthly natural gas prices by region |
| `pipeline_runs` | Metadata for every pipeline execution |
| `data_quality_checks` | Validation results per product type per run |

---

## Data Sources

- **EIA Open Data API v2** — U.S. Energy Information Administration  
  Free government data. Register at [eia.gov/opendata](https://www.eia.gov/opendata/register.php)

---

## Design Decisions

**Why MongoDB over a SQL database?**  
Energy price data varies in structure across product types and regions. A document store handles this flexible schema better than rigid relational tables.

**Why upsert instead of insert?**  
Pipelines fail and get rerun. Upsert logic ensures rerunning a DAG never creates duplicate records.

**Why save raw data separately?**  
The raw collection is an immutable audit trail. If transformation logic changes later, historical data can be reprocessed from the source without calling the API again.

**Why validate after transform, not before?**  
Transformation normalises the data into a consistent shape first. Validation then works against a predictable schema, making checks simpler and more reliable.

---

## Author

Built by Joan Matata as a data engineering portfolio project.  
Learning path: Python → API ingestion → MongoDB → Flask → Airflow 3.
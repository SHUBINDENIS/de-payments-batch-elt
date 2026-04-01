# de-payments-batch-elt

`de-payments-batch-elt` is a production-style batch ELT repository built around a realistic payments reporting workflow. It demonstrates Airflow orchestration, date-scoped idempotent loads, historical backfills, SQL-based transformations, and analytics-ready marts for finance and merchant operations.

Key entrypoints:

- orchestration: [`src/dags/payments_daily_elt.py`](src/dags/payments_daily_elt.py)
- pipeline logic: [`src/de_payments_batch_elt/orchestration/pipeline.py`](src/de_payments_batch_elt/orchestration/pipeline.py)
- transformations: [`sql/staging/`](sql/staging/) and [`sql/marts/`](sql/marts/)
- operations docs: [`docs/README.md`](docs/README.md)

## 1. Problem

A fintech platform receives payment events from a payments API while customer and merchant reference datasets are maintained as controlled CSV snapshots. Finance and operations teams need daily reporting that is stable enough for revenue tracking and merchant performance reviews:

- payments by day
- revenue by country
- successful vs failed transaction trends
- customer-level payment aggregates
- merchant-level KPIs

The challenge is operational, not just analytical:

- the same day may need to be rerun after an upstream fix
- payment events can arrive with duplicate business keys and later `updated_at` values
- historical ranges must be backfilled without duplicating facts
- marts must be deterministic for a given execution date

This repository solves that with a date-partitioned ELT pipeline where every run is scoped to one `execution_date`, the affected slice is replaced safely, and downstream marts are rebuilt from standardized staging tables.

## 2. Architecture

```mermaid
flowchart LR
    A[Mock Payments API] --> B[Airflow DAG]
    C[customers.csv] --> B
    D[merchants.csv] --> B
    B --> E[raw_payments]
    C --> F[stg_customers]
    D --> G[stg_merchants]
    E --> H[stg_payments]
    F --> I[mart_customer_payments]
    G --> J[mart_merchant_performance]
    H --> K[mart_daily_payments]
    H --> L[mart_revenue_by_country]
    H --> I
    H --> J
```

The orchestration flow is intentionally split into operationally meaningful tasks:

1. load reference data
2. ingest one payment slice for `execution_date`
3. validate the raw slice
4. build staging models
5. publish marts
6. run post-publish checks

Partition/date-based logic is the core reliability pattern. A run for `2026-01-02` only mutates rows where `execution_date = '2026-01-02'` or `payment_date = '2026-01-02'`. Reruns are safe because the pipeline deletes the target slice and rebuilds it deterministically from the same source snapshot.

## 3. Stack

- Python: ingestion, validation, orchestration glue, and local CLI
- Apache Airflow: scheduled orchestration, retries, and date-driven backfills
- Postgres: raw, staging, and mart storage
- SQL: transformation logic kept in reviewable model files instead of being hidden in Python
- Docker Compose: local reproducibility for Postgres, Airflow, and the mock API
- pytest: local unit and SQL integration tests
- GitHub Actions: lint, tests, and scaffold validation

## 4. Data Flow

### Ingest

The pipeline fetches payment events from a local mock API that serves deterministic JSON slices by date. Customer and merchant reference data are loaded from versioned CSV seeds.

### Validate

The ingestion layer validates required fields, status values, and date alignment before writing raw data. A bad payload fails the run before it can pollute downstream tables.

### Standardize

`raw_payments` preserves the source slice and metadata. `stg_payments` deduplicates by `payment_id` using the latest `updated_at`, normalizes statuses, and exposes a single clean record per payment for the target date. `stg_customers` and `stg_merchants` standardize reference data.

### Transform

Four marts are built from the staging layer:

- `mart_daily_payments`
- `mart_revenue_by_country`
- `mart_customer_payments`
- `mart_merchant_performance`

### Publish

Each mart is rebuilt only for the requested `payment_date`, which keeps reruns cheap and makes backfills predictable.

## 5. How to Run

### Start services

```bash
make bootstrap
make up
```

Services:

- Airflow UI: `http://localhost:8080`
- Mock payments API: `http://localhost:8000`
- Postgres: `localhost:5432`

### Install local Python dependencies

```bash
python -m pip install -e ".[dev]"
```

### Run one pipeline slice locally

```bash
make run DATE=2026-01-01
```

### Run a backfill range locally

```bash
make backfill START=2026-01-01 END=2026-01-03
```

### Run an Airflow backfill range

```bash
make airflow-backfill START=2026-01-01 END=2026-01-03
```

### Run the Airflow DAG for one day

```bash
make airflow-test DATE=2026-01-02
```

### Run tests

```bash
make test
```

### Inspect result tables

```bash
make inspect TABLE=mart_daily_payments LIMIT=20
make inspect TABLE=mart_merchant_performance LIMIT=20
```

### Navigate the repo

- docs index: [`docs/README.md`](docs/README.md)
- architecture: [`docs/architecture.md`](docs/architecture.md)
- runbook: [`docs/runbook.md`](docs/runbook.md)
- DAG: [`src/dags/payments_daily_elt.py`](src/dags/payments_daily_elt.py)
- CLI entrypoint: [`src/de_payments_batch_elt/cli.py`](src/de_payments_batch_elt/cli.py)
- tests: [`tests/`](tests/)

## 6. Backfill Strategy

Backfills are inclusive date-range executions over the same single-day pipeline function used by Airflow. The implementation uses a simple and explicit pattern:

1. fetch the deterministic source slice for one `execution_date`
2. `DELETE` the affected raw/staging/mart partition
3. `INSERT ... SELECT` rebuilt rows for that date only
4. validate row counts and business sanity checks

Why this is idempotent:

- `raw_payments` is slice-replaced by `execution_date`
- `stg_payments` is slice-replaced by `payment_date`
- each mart is slice-replaced by `payment_date`
- duplicate source records are collapsed in staging using `ROW_NUMBER()` over `payment_id ORDER BY updated_at DESC`

Example reruns:

```bash
make run DATE=2026-01-02
make backfill START=2026-01-01 END=2026-01-03
docker compose exec airflow-scheduler airflow dags backfill payments_daily_elt \
  --start-date 2026-01-01 \
  --end-date 2026-01-03
```

## 7. Failure Handling

Common failure scenarios and expected recovery behavior:

- Missing source slice: the ingestion task fails fast before raw writes happen
- Malformed payload: validation rejects the batch and the date remains absent from downstream tables
- Partial rerun after logic fix: rerun the affected date only, because the pipeline is date-scoped and idempotent
- Duplicate or corrected payment event: raw keeps both records in the slice, staging keeps only the latest version per `payment_id`
- Reference data issue: reload corrected CSV seeds and rerun the affected dates

Operational safeguards in the DAG:

- retries for transient source or database failures
- explicit logging per task and execution date
- isolated failure points between ingestion, staging, marts, and validation
- deterministic sample data so local reruns are reproducible

The step-by-step response procedures live in [docs/runbook.md](docs/runbook.md).

## 8. Result Tables

### `mart_daily_payments`

Answers:

- How many payments were attempted on a given day?
- What share succeeded vs failed?
- How much volume and fee revenue was captured?

### `mart_revenue_by_country`

Answers:

- Which billing countries generated the most captured volume?
- Where is failure concentration growing?

### `mart_customer_payments`

Answers:

- Which customer segments drive payment volume?
- Which customers had multiple failed transactions on the same day?

### `mart_merchant_performance`

Answers:

- Which merchants have the weakest success rate?
- Which merchants generate the highest fee revenue and GMV?

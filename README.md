# de-payments-batch-elt

Production-style batch ELT scaffold for payment operations data. The repository is designed to demonstrate orchestration, idempotent reruns, backfills, and business-facing marts.

## 1. Problem

Finance teams need a reliable daily view of payments, refunds, and settlement delays. Source data arrives from a partner API or CSV drop, may be late or partially re-sent, and must be loaded without creating duplicate business facts.

## 2. Architecture

```mermaid
flowchart LR
    A[Partner API / CSV] --> B[Airflow DAG]
    B --> C[Raw landing files]
    C --> D[stg_payments]
    D --> E[fct_daily_payments]
    D --> F[dim_payment_method]
    E --> G[Finance dashboard]
    F --> G
```

The pipeline uses Airflow for date-partitioned orchestration and Postgres for storage plus SQL-based transformations. Each run is scoped to a logical processing date so reruns are deterministic.

## 3. Stack

- Airflow: scheduling, retries, and date-based backfills
- Postgres: raw, staging, and mart tables
- SQL transformations: predictable, reviewable business logic
- Docker Compose: reproducible local environment
- GitHub Actions: lint, tests, and scaffold validation

## 4. Data flow

1. `payments_daily_elt` starts with an explicit `logical_date`.
2. Raw data is pulled from API or a fallback CSV and stored in a landing location.
3. A staging load deduplicates by `payment_id` and `updated_at`.
4. Mart SQL aggregates payment volume, approval rate, and settlement lag per day.
5. Reruns replace the affected date partition instead of appending blindly.

## 5. How to run

```bash
make up
```

Once services are up, Airflow is available at `http://localhost:8080` and Postgres at `localhost:5432`.

## 6. Results

The scaffold is prepared for these output tables:

- `raw_payments_ingest`: source payload per ingestion batch
- `stg_payments`: deduplicated payment records with normalized status values
- `fct_daily_payments`: daily payment KPIs for finance and operations
- `dim_payment_method`: payment method attributes for slicing metrics

## 7. Operations

- Backfill: run one or more historical dates with `airflow dags backfill payments_daily_elt`
- Retries: task-level retries are configured in the DAG for transient API and load issues
- Common failures: missing source file, schema drift, partial day reload, late-arriving settlement updates
- Monitoring: Airflow task state plus row-count checks on staging and mart outputs
- SLA: daily mart ready by `08:00 Europe/Amsterdam`

### Backfill strategy

Backfills are partition-based. Each task only mutates the target date partition, so rerunning `2026-01-05` does not affect other dates. The intended write pattern is `DELETE WHERE business_date = :logical_date` followed by deterministic reload.

### Failure handling

Failures should land in Airflow with enough context to decide whether to retry, rerun a partition, or quarantine malformed source data. The runbook documents the expected operator actions.

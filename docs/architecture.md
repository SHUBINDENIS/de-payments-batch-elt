# Architecture

## System overview

This project models a small but production-style batch ELT pipeline for payment reporting. The design goal is not just "move data from A to B" but "rerun a specific business date safely and explain what the marts mean."

```mermaid
flowchart TD
    A[Mock payments API] --> B[ingest_payments task]
    C[customers.csv] --> D[load_reference_data task]
    E[merchants.csv] --> D
    B --> F[raw_payments]
    D --> G[stg_customers]
    D --> H[stg_merchants]
    F --> I[build_staging task]
    I --> J[stg_payments]
    J --> K[build_marts task]
    G --> K
    H --> K
    K --> L[mart_daily_payments]
    K --> M[mart_revenue_by_country]
    K --> N[mart_customer_payments]
    K --> O[mart_merchant_performance]
    O --> P[merchant ops review]
    M --> Q[finance reporting]
```

## Repository layers

- `src/de_payments_batch_elt/ingestion/`: API and CSV ingestion helpers
- `src/de_payments_batch_elt/orchestration/`: date-scoped pipeline orchestration used by CLI and Airflow
- `src/de_payments_batch_elt/transformations/`: SQL execution helpers and slice-rebuild logic
- `src/de_payments_batch_elt/utils/`: date parsing, database helpers, SQL rendering, and logging
- `src/dags/`: Airflow DAG entrypoint
- `sql/ddl/`: schema and index definitions
- `sql/staging/`: standardization and deduplication models
- `sql/marts/`: business-facing marts
- `data/sample/`: deterministic mock API slices
- `data/seeds/`: customer and merchant reference data

## Execution model

The pipeline processes one logical partition at a time.

- Input partition key: `execution_date`
- Payment business key: `payment_id`
- Mart partition key: `payment_date`

For a run on `2026-01-02`:

1. reference CSVs are loaded
2. only `2026-01-02` payment events are fetched
3. `raw_payments` rows for `execution_date = '2026-01-02'` are replaced
4. `stg_payments` rows for `payment_date = '2026-01-02'` are replaced
5. each mart replaces only the `payment_date = '2026-01-02'` slice

This makes reruns and backfills safe by construction.

## Idempotency strategy

Idempotency is implemented with two layers of protection:

1. Slice replacement
   Raw, staging, and mart tables delete only the targeted date slice before inserting rebuilt data.

2. In-slice deduplication
   `stg_payments` uses `ROW_NUMBER()` ordered by `updated_at DESC` so corrected duplicates collapse into one latest record.

That combination handles both operator reruns and duplicate upstream events.

## Operational trade-offs

- The project prefers explicit delete-and-rebuild semantics over more abstract incremental frameworks because clarity of rerun behavior matters more than framework abstraction in this operating model.
- Customer and merchant dimensions are fully refreshed from CSV seeds because they are small, controlled reference datasets in this scenario.
- SQL stays as standalone files so business logic can be reviewed independently from orchestration code.

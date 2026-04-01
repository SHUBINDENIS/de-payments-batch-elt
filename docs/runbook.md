# Runbook

## Standard start

```bash
make bootstrap
make up
python -m pip install -e ".[dev]"
```

## Run one day locally

```bash
make run DATE=2026-01-02
```

## Rerun a failed day

Use the same command again for the affected date. The pipeline is designed to be idempotent and slice-replacing.

```bash
make run DATE=2026-01-02
```

If the run happened inside Airflow:

```bash
docker compose exec airflow-scheduler airflow dags test payments_daily_elt 2026-01-02
```

## Backfill a date range

Local CLI:

```bash
make backfill START=2026-01-01 END=2026-01-03
```

Airflow:

```bash
docker compose exec airflow-scheduler airflow dags backfill payments_daily_elt \
  --start-date 2026-01-01 \
  --end-date 2026-01-03
```

## Inspect tables

Use the built-in inspect command:

```bash
make inspect TABLE=raw_payments LIMIT=20
make inspect TABLE=stg_payments LIMIT=20
make inspect TABLE=mart_daily_payments LIMIT=20
```

Or query Postgres directly:

```bash
docker compose exec postgres psql -U postgres -d payments -c \
  "SELECT * FROM mart_merchant_performance ORDER BY payment_date, merchant_id;"
```

## Common failure cases

### Mock API unavailable

- Confirm the service is up with `docker compose ps`
- Check `http://localhost:8000/health`
- Review `docker compose logs mock-api`

### Validation failure on a payment slice

- Inspect the payload for missing fields or wrong `payment_date`
- Fix the source file behind the mock API
- Rerun the affected date only

### Duplicate business keys in marts

- Check whether `updated_at` ordering still reflects the correct latest record
- Inspect `raw_payments` for the affected `payment_id`
- Rerun the slice after adjusting deduplication logic if needed

### Empty mart output for a day

- Verify that `raw_payments` and `stg_payments` contain the target date
- Check whether all source rows failed validation or were filtered out

## Debugging steps

1. Confirm source availability:
   `curl http://localhost:8000/payments?date=2026-01-02`
2. Inspect the raw slice:
   `make inspect TABLE=raw_payments LIMIT=20`
3. Inspect staging:
   `make inspect TABLE=stg_payments LIMIT=20`
4. Inspect marts:
   `make inspect TABLE=mart_daily_payments LIMIT=20`
5. Review Airflow task logs if the run was scheduler-driven:
   `docker compose logs airflow-scheduler`

## Success criteria

- the target date exists in `raw_payments`
- the target date exists in `stg_payments`
- each required mart contains the target `payment_date`
- rerunning the same date does not increase row counts unexpectedly

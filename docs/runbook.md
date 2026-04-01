# Runbook

## Standard start

```bash
make up
```

## Trigger a historical reload

```bash
docker compose exec airflow-scheduler airflow dags backfill payments_daily_elt \
  --start-date 2026-01-01 \
  --end-date 2026-01-03
```

## Common incidents

### Source file missing

- Confirm the expected API extract or CSV landed for the requested date.
- Pause downstream mart rebuild if the raw load is incomplete.

### Duplicate rows in staging

- Verify deduplication keys still match the source contract.
- Rerun the affected partition after fixing the load logic.

### Late settlement updates

- Reprocess the affected settlement date plus the next reporting window if daily aggregates depend on final settlement status.

## Success criteria

- DAG run completed successfully
- row counts are non-zero for the target date
- mart tables updated before SLA cutoff

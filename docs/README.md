# Docs Index

Primary repository documentation:

- [Architecture](architecture.md)
  System overview, execution model, idempotency strategy, and repository layers
- [Runbook](runbook.md)
  Local execution, Airflow reruns, backfills, inspection commands, and failure recovery

Main code entrypoints:

- [Airflow DAG](../src/dags/payments_daily_elt.py)
- [Pipeline orchestration](../src/de_payments_batch_elt/orchestration/pipeline.py)
- [CLI](../src/de_payments_batch_elt/cli.py)
- [Staging SQL](../sql/staging/)
- [Mart SQL](../sql/marts/)

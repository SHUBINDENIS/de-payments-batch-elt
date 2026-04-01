from datetime import datetime, timedelta

from airflow.decorators import dag, task

from de_payments_batch_elt.orchestration.pipeline import (
    bootstrap_database,
    build_staging_models,
    ingest_payments_slice,
    load_reference_data,
    publish_marts,
    run_post_publish_checks,
    validate_raw_slice,
)


@dag(
    dag_id="payments_daily_elt",
    schedule="0 6 * * *",
    start_date=datetime(2026, 1, 1),
    catchup=True,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=10)},
    tags=["payments", "batch", "idempotent"],
)
def payments_daily_elt():
    @task
    def bootstrap() -> str:
        bootstrap_database()
        return "database_ready"

    @task
    def refresh_reference_data(_: str) -> dict[str, int]:
        return load_reference_data()

    @task
    def ingest(logical_date: str) -> int:
        return ingest_payments_slice(datetime.fromisoformat(logical_date).date())

    @task
    def validate(logical_date: str, _: int) -> int:
        return validate_raw_slice(datetime.fromisoformat(logical_date).date())

    @task
    def build_staging(logical_date: str, _: int) -> int:
        return build_staging_models(datetime.fromisoformat(logical_date).date())

    @task
    def build_marts(logical_date: str, _: int) -> dict[str, int]:
        return publish_marts(datetime.fromisoformat(logical_date).date())

    @task
    def publish_checks(logical_date: str, _: dict[str, int]) -> dict[str, int]:
        return run_post_publish_checks(datetime.fromisoformat(logical_date).date())

    current_date = "{{ ds }}"
    database_ready = bootstrap()
    reference_data = refresh_reference_data(database_ready)
    raw_rows = ingest(current_date)
    validated_rows = validate(current_date, raw_rows)
    staged_rows = build_staging(current_date, validated_rows)
    mart_rows = build_marts(current_date, staged_rows)
    publish_checks(current_date, mart_rows)


dag = payments_daily_elt()

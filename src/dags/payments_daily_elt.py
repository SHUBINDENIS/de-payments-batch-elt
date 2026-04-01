from datetime import datetime, timedelta

from airflow.decorators import dag, task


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
    def extract_source(logical_date: str) -> str:
        # The real implementation should fetch API or CSV data for one date only.
        return f"landing/payments_{logical_date}.csv"

    @task
    def load_staging(source_path: str, logical_date: str) -> str:
        # Intended pattern: replace the target partition, then reload deterministically.
        return f"loaded {source_path} into stg_payments for {logical_date}"

    @task
    def build_marts(logical_date: str) -> str:
        return f"built marts for {logical_date}"

    current_date = "{{ ds }}"
    build_marts(load_staging(extract_source(current_date), current_date))


dag = payments_daily_elt()

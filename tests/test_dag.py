from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DAG_TEXT = (ROOT / "src" / "dags" / "payments_daily_elt.py").read_text(encoding="utf-8")


def test_dag_has_expected_schedule_and_tags() -> None:
    assert 'dag_id="payments_daily_elt"' in DAG_TEXT
    assert 'schedule="0 6 * * *"' in DAG_TEXT
    assert 'tags=["payments", "batch", "idempotent"]' in DAG_TEXT


def test_dag_default_retry_policy_is_configured() -> None:
    assert 'default_args={"retries": 2, "retry_delay": timedelta(minutes=10)}' in DAG_TEXT


def test_dag_contains_operationally_meaningful_tasks() -> None:
    for task_name in (
        "bootstrap",
        "refresh_reference_data",
        "ingest",
        "validate",
        "build_staging",
        "build_marts",
        "publish_checks",
    ):
        assert f"def {task_name}" in DAG_TEXT

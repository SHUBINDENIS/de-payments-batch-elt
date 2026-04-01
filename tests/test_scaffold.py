from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_readme_contains_required_sections() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    for section in (
        "## 1. Problem",
        "## 2. Architecture",
        "## 3. Stack",
        "## 4. Data Flow",
        "## 5. How to Run",
        "## 6. Backfill Strategy",
        "## 7. Failure Handling",
        "## 8. Result Tables",
    ):
        assert section in text


def test_repository_contains_expected_layers() -> None:
    assert (ROOT / "docs" / "README.md").exists()
    assert (ROOT / "src" / "dags" / "payments_daily_elt.py").exists()
    assert (ROOT / "src" / "de_payments_batch_elt" / "ingestion" / "payments_source.py").exists()
    assert (ROOT / "src" / "de_payments_batch_elt" / "orchestration" / "pipeline.py").exists()
    assert (ROOT / "sql" / "staging" / "stg_payments.sql").exists()
    assert (ROOT / "sql" / "marts" / "mart_merchant_performance.sql").exists()
    assert (ROOT / "data" / "sample" / "api" / "payments_2026-01-01.json").exists()

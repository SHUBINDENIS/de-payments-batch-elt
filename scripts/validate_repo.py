from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"

REQUIRED_PATHS = [
    ROOT / "Makefile",
    ROOT / "compose.yml",
    ROOT / ".env.example",
    ROOT / ".gitignore",
    ROOT / ".github" / "workflows" / "ci.yml",
    ROOT / "docs" / "architecture.md",
    ROOT / "docs" / "runbook.md",
    ROOT / "docs" / "README.md",
    ROOT / "docker" / "airflow" / "Dockerfile",
    ROOT / "docker" / "mock_api" / "Dockerfile",
    ROOT / "data" / "sample" / "api" / "payments_2026-01-01.json",
    ROOT / "data" / "seeds" / "customers.csv",
    ROOT / "data" / "seeds" / "merchants.csv",
    ROOT / "src" / "dags" / "payments_daily_elt.py",
    ROOT / "src" / "de_payments_batch_elt" / "cli.py",
    ROOT / "src" / "de_payments_batch_elt" / "validation.py",
    ROOT / "src" / "de_payments_batch_elt" / "orchestration" / "pipeline.py",
    ROOT / "sql" / "ddl" / "01_tables.sql",
    ROOT / "sql" / "staging" / "stg_payments.sql",
    ROOT / "sql" / "marts" / "mart_daily_payments.sql",
    ROOT / "sql" / "marts" / "mart_revenue_by_country.sql",
    ROOT / "sql" / "marts" / "mart_customer_payments.sql",
    ROOT / "sql" / "marts" / "mart_merchant_performance.sql",
    ROOT / "tests" / "test_scaffold.py",
    ROOT / "tests" / "test_dates.py",
    ROOT / "tests" / "test_validation.py",
    ROOT / "tests" / "test_sql_models.py",
    ROOT / "tests" / "test_cli.py",
    ROOT / "tests" / "test_dag.py",
]

README_SECTIONS = [
    "## 1. Problem",
    "## 2. Architecture",
    "## 3. Stack",
    "## 4. Data Flow",
    "## 5. How to Run",
    "## 6. Backfill Strategy",
    "## 7. Failure Handling",
    "## 8. Result Tables",
]


def main() -> None:
    missing = [str(path.relative_to(ROOT)) for path in REQUIRED_PATHS if not path.exists()]
    if missing:
        raise SystemExit(f"Missing required files: {missing}")

    text = README.read_text(encoding="utf-8")
    missing_sections = [section for section in README_SECTIONS if section not in text]
    if missing_sections:
        raise SystemExit(f"README missing sections: {missing_sections}")

    required_terms = [
        "mart_daily_payments",
        "mart_revenue_by_country",
        "mart_customer_payments",
        "mart_merchant_performance",
        "Airflow",
        "idempotent",
    ]
    missing_terms = [term for term in required_terms if term not in text]
    if missing_terms:
        raise SystemExit(f"README missing required terms: {missing_terms}")

    print("Repository scaffold is valid.")


if __name__ == "__main__":
    main()

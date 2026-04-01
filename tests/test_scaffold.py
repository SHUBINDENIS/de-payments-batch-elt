import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ScaffoldTests(unittest.TestCase):
    def test_readme_contains_required_sections(self) -> None:
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for section in (
            "## 1. Problem",
            "## 2. Architecture",
            "## 3. Stack",
            "## 4. Data flow",
            "## 5. How to run",
            "## 6. Results",
            "## 7. Operations",
        ):
            self.assertIn(section, text)

    def test_repository_contains_airflow_and_sql_layers(self) -> None:
        self.assertTrue((ROOT / "src" / "dags" / "payments_daily_elt.py").exists())
        self.assertTrue((ROOT / "src" / "sql" / "staging" / "stg_payments.sql").exists())
        self.assertTrue((ROOT / "src" / "sql" / "marts" / "fct_payments_daily.sql").exists())


if __name__ == "__main__":
    unittest.main()

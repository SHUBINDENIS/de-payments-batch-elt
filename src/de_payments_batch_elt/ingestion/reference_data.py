import csv
from pathlib import Path

from de_payments_batch_elt.settings import BatchPipelineSettings


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _parse_bool(value: str) -> bool:
    return value.strip().lower() == "true"


def load_customers(settings: BatchPipelineSettings) -> list[dict[str, object]]:
    path = settings.data_dir / "seeds" / "customers.csv"
    return [
        {
            "customer_id": row["customer_id"],
            "customer_country": row["customer_country"],
            "customer_segment": row["customer_segment"],
            "acquired_at": row["acquired_at"],
            "is_test_account": _parse_bool(row["is_test_account"]),
        }
        for row in _read_csv(path)
    ]


def load_merchants(settings: BatchPipelineSettings) -> list[dict[str, object]]:
    path = settings.data_dir / "seeds" / "merchants.csv"
    return [
        {
            "merchant_id": row["merchant_id"],
            "merchant_name": row["merchant_name"],
            "merchant_country": row["merchant_country"],
            "vertical": row["vertical"],
            "settlement_tier": row["settlement_tier"],
        }
        for row in _read_csv(path)
    ]

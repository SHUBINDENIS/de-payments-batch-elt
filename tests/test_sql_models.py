from datetime import date, datetime, timezone
import json
from pathlib import Path
import sqlite3

import pytest

from de_payments_batch_elt.ingestion.payments_source import load_payments_from_file
from de_payments_batch_elt.ingestion.reference_data import load_customers, load_merchants
from de_payments_batch_elt.settings import BatchPipelineSettings
from de_payments_batch_elt.utils.sql import render_sql
from de_payments_batch_elt.validation import validate_payment_records


ROOT = Path(__file__).resolve().parents[1]


def _sqlite_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:")
    for ddl_file in sorted((ROOT / "sql" / "ddl").glob("*.sql")):
        connection.executescript(ddl_file.read_text(encoding="utf-8"))
    return connection


def _seed_reference_tables(connection: sqlite3.Connection, settings: BatchPipelineSettings) -> None:
    customers = load_customers(settings)
    merchants = load_merchants(settings)

    connection.executemany(
        """
        INSERT INTO seed_customers (
            customer_id,
            customer_country,
            customer_segment,
            acquired_at,
            is_test_account
        ) VALUES (?, ?, ?, ?, ?)
        """,
        [
            (
                row["customer_id"],
                row["customer_country"],
                row["customer_segment"],
                row["acquired_at"],
                row["is_test_account"],
            )
            for row in customers
        ],
    )
    connection.executemany(
        """
        INSERT INTO seed_merchants (
            merchant_id,
            merchant_name,
            merchant_country,
            vertical,
            settlement_tier
        ) VALUES (?, ?, ?, ?, ?)
        """,
        [
            (
                row["merchant_id"],
                row["merchant_name"],
                row["merchant_country"],
                row["vertical"],
                row["settlement_tier"],
            )
            for row in merchants
        ],
    )


def _seed_raw_payments(
    connection: sqlite3.Connection,
    settings: BatchPipelineSettings,
    execution_date: date,
) -> None:
    records = validate_payment_records(
        load_payments_from_file(settings, execution_date),
        execution_date.isoformat(),
    )
    ingested_at = datetime.now(timezone.utc).isoformat()
    connection.executemany(
        """
        INSERT INTO raw_payments (
            execution_date,
            payment_id,
            payment_date,
            customer_id,
            merchant_id,
            country_code,
            currency,
            payment_amount,
            fee_amount,
            status,
            payment_method,
            created_at,
            updated_at,
            source_name,
            raw_payload,
            ingested_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                execution_date.isoformat(),
                row["payment_id"],
                row["payment_date"],
                row["customer_id"],
                row["merchant_id"],
                row["country_code"],
                row["currency"],
                row["amount"],
                row["fee_amount"],
                row["status"],
                row["payment_method"],
                row["created_at"].isoformat(),
                row["updated_at"].isoformat(),
                "mock_payments_api",
                json.dumps(row, default=str, sort_keys=True),
                ingested_at,
            )
            for row in records
        ],
    )


def _build_models(
    connection: sqlite3.Connection,
    settings: BatchPipelineSettings,
    execution_date: date,
) -> None:
    connection.execute(
        f"INSERT INTO stg_customers {render_sql(settings.sql_dir / 'staging' / 'stg_customers.sql')}"
    )
    connection.execute(
        f"INSERT INTO stg_merchants {render_sql(settings.sql_dir / 'staging' / 'stg_merchants.sql')}"
    )
    connection.execute(
        f"INSERT INTO stg_payments {render_sql(settings.sql_dir / 'staging' / 'stg_payments.sql', execution_date)}"
    )
    for mart_name in (
        "mart_daily_payments",
        "mart_revenue_by_country",
        "mart_customer_payments",
        "mart_merchant_performance",
    ):
        connection.execute(
            f"INSERT INTO {mart_name} {render_sql(settings.sql_dir / 'marts' / f'{mart_name}.sql', execution_date)}"
        )


def test_staging_deduplicates_corrected_payments() -> None:
    settings = BatchPipelineSettings.from_env()
    execution_date = date(2026, 1, 1)
    connection = _sqlite_connection()
    _seed_reference_tables(connection, settings)
    _seed_raw_payments(connection, settings, execution_date)
    _build_models(connection, settings, execution_date)

    stage_count = connection.execute(
        "SELECT COUNT(*) FROM stg_payments WHERE payment_date = ?",
        (execution_date.isoformat(),),
    ).fetchone()[0]
    corrected_status = connection.execute(
        "SELECT status FROM stg_payments WHERE payment_id = 'pmt_1005'",
    ).fetchone()[0]

    assert stage_count == 5
    assert corrected_status == "succeeded"


def test_marts_publish_expected_business_metrics() -> None:
    settings = BatchPipelineSettings.from_env()
    execution_date = date(2026, 1, 1)
    connection = _sqlite_connection()
    _seed_reference_tables(connection, settings)
    _seed_raw_payments(connection, settings, execution_date)
    _build_models(connection, settings, execution_date)

    daily_row = connection.execute(
        """
        SELECT
            payments_total,
            successful_payments,
            failed_payments,
            refunded_payments,
            attempted_amount,
            captured_amount,
            fee_revenue,
            success_rate
        FROM mart_daily_payments
        WHERE payment_date = ?
        """,
        (execution_date.isoformat(),),
    ).fetchone()

    merchant_row = connection.execute(
        """
        SELECT payments_total, successful_payments, success_rate, gross_merchant_value, fee_revenue
        FROM mart_merchant_performance
        WHERE payment_date = ? AND merchant_id = 'mrc_001'
        """,
        (execution_date.isoformat(),),
    ).fetchone()

    assert daily_row[0:4] == (5, 4, 1, 0)
    assert daily_row[4] == pytest.approx(534.49)
    assert daily_row[5] == pytest.approx(444.99)
    assert daily_row[6] == pytest.approx(6.97)
    assert daily_row[7] == pytest.approx(0.8)

    assert merchant_row[0] == 2
    assert merchant_row[1] == 2
    assert merchant_row[2] == pytest.approx(1.0)
    assert merchant_row[3] == pytest.approx(185.0)
    assert merchant_row[4] == pytest.approx(2.77)

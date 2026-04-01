import json
from datetime import datetime, timezone

from de_payments_batch_elt.ingestion.reference_data import load_customers, load_merchants
from de_payments_batch_elt.settings import BatchPipelineSettings
from de_payments_batch_elt.utils.db import execute_sql


def load_seed_tables(conn: object, settings: BatchPipelineSettings) -> dict[str, int]:
    customers = load_customers(settings)
    merchants = load_merchants(settings)

    execute_sql(conn, "DELETE FROM seed_customers")
    execute_sql(conn, "DELETE FROM seed_merchants")

    with conn.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO seed_customers (
                customer_id,
                customer_country,
                customer_segment,
                acquired_at,
                is_test_account
            ) VALUES (%s, %s, %s, %s, %s)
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
        cursor.executemany(
            """
            INSERT INTO seed_merchants (
                merchant_id,
                merchant_name,
                merchant_country,
                vertical,
                settlement_tier
            ) VALUES (%s, %s, %s, %s, %s)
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

    return {"seed_customers": len(customers), "seed_merchants": len(merchants)}


def load_raw_payments(
    conn: object,
    settings: BatchPipelineSettings,
    execution_date: str,
    records: list[dict[str, object]],
) -> int:
    ingested_at = datetime.now(timezone.utc)
    execute_sql(conn, "DELETE FROM raw_payments WHERE execution_date = %s", (execution_date,))

    with conn.cursor() as cursor:
        cursor.executemany(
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
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            [
                (
                    execution_date,
                    record["payment_id"],
                    record["payment_date"],
                    record["customer_id"],
                    record["merchant_id"],
                    record["country_code"],
                    record["currency"],
                    record["amount"],
                    record["fee_amount"],
                    record["status"],
                    record["payment_method"],
                    record["created_at"],
                    record["updated_at"],
                    settings.source_name,
                    json.dumps(record, sort_keys=True, default=str),
                    ingested_at,
                )
                for record in records
            ],
        )

    return len(records)

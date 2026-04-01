from datetime import date

from de_payments_batch_elt.settings import BatchPipelineSettings
from de_payments_batch_elt.utils.db import execute_sql, execute_sql_files, fetch_value
from de_payments_batch_elt.utils.sql import render_sql


def bootstrap_database(conn: object, settings: BatchPipelineSettings) -> None:
    execute_sql_files(conn, sorted((settings.sql_dir / "ddl").glob("*.sql")))


def build_reference_staging(conn: object, settings: BatchPipelineSettings) -> dict[str, int]:
    dimension_models = {
        "stg_customers": settings.sql_dir / "staging" / "stg_customers.sql",
        "stg_merchants": settings.sql_dir / "staging" / "stg_merchants.sql",
    }
    row_counts: dict[str, int] = {}

    for table_name, sql_path in dimension_models.items():
        execute_sql(conn, f"DELETE FROM {table_name}")
        execute_sql(conn, f"INSERT INTO {table_name} {render_sql(sql_path)}")
        row_counts[table_name] = int(fetch_value(conn, f"SELECT COUNT(*) FROM {table_name}"))

    return row_counts


def build_staging_slice(conn: object, settings: BatchPipelineSettings, execution_date: date) -> int:
    execute_sql(conn, "DELETE FROM stg_payments WHERE payment_date = %s", (execution_date.isoformat(),))
    execute_sql(
        conn,
        f"INSERT INTO stg_payments {render_sql(settings.sql_dir / 'staging' / 'stg_payments.sql', execution_date)}",
    )
    return int(
        fetch_value(
            conn,
            "SELECT COUNT(*) FROM stg_payments WHERE payment_date = %s",
            (execution_date.isoformat(),),
        )
    )


def build_mart_slices(conn: object, settings: BatchPipelineSettings, execution_date: date) -> dict[str, int]:
    mart_models = {
        "mart_daily_payments": settings.sql_dir / "marts" / "mart_daily_payments.sql",
        "mart_revenue_by_country": settings.sql_dir / "marts" / "mart_revenue_by_country.sql",
        "mart_customer_payments": settings.sql_dir / "marts" / "mart_customer_payments.sql",
        "mart_merchant_performance": settings.sql_dir / "marts" / "mart_merchant_performance.sql",
    }
    row_counts: dict[str, int] = {}

    for table_name, sql_path in mart_models.items():
        execute_sql(conn, f"DELETE FROM {table_name} WHERE payment_date = %s", (execution_date.isoformat(),))
        execute_sql(conn, f"INSERT INTO {table_name} {render_sql(sql_path, execution_date)}")
        row_counts[table_name] = int(
            fetch_value(
                conn,
                f"SELECT COUNT(*) FROM {table_name} WHERE payment_date = %s",
                (execution_date.isoformat(),),
            )
        )

    return row_counts

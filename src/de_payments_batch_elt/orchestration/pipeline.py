from dataclasses import dataclass
from datetime import date
import logging

from de_payments_batch_elt.ingestion.loaders import load_raw_payments, load_seed_tables
from de_payments_batch_elt.ingestion.payments_source import fetch_payments_for_date
from de_payments_batch_elt.settings import BatchPipelineSettings
from de_payments_batch_elt.transformations.sql_runner import (
    bootstrap_database as bootstrap_database_models,
    build_mart_slices,
    build_reference_staging,
    build_staging_slice,
)
from de_payments_batch_elt.utils.dates import daterange
from de_payments_batch_elt.utils.db import connect, fetch_rows, fetch_value
from de_payments_batch_elt.utils.logging import configure_logging
from de_payments_batch_elt.validation import validate_payment_records


LOGGER = logging.getLogger(__name__)
INSPECTABLE_TABLES = {
    "raw_payments",
    "stg_payments",
    "stg_customers",
    "stg_merchants",
    "mart_daily_payments",
    "mart_revenue_by_country",
    "mart_customer_payments",
    "mart_merchant_performance",
}


@dataclass(frozen=True)
class PipelineSummary:
    execution_date: str
    raw_rows: int
    staged_rows: int
    mart_rows: dict[str, int]


def _settings_or_default(settings: BatchPipelineSettings | None) -> BatchPipelineSettings:
    return settings or BatchPipelineSettings.from_env()


def bootstrap_database(settings: BatchPipelineSettings | None = None) -> None:
    current_settings = _settings_or_default(settings)
    configure_logging(current_settings.log_level)
    with connect(current_settings) as conn:
        bootstrap_database_models(conn, current_settings)
    LOGGER.info("Database objects ensured.")


def load_reference_data(settings: BatchPipelineSettings | None = None) -> dict[str, int]:
    current_settings = _settings_or_default(settings)
    configure_logging(current_settings.log_level)
    with connect(current_settings) as conn:
        load_seed_tables(conn, current_settings)
        counts = build_reference_staging(conn, current_settings)
    LOGGER.info("Reference data refreshed: %s", counts)
    return counts


def ingest_payments_slice(execution_date: date, settings: BatchPipelineSettings | None = None) -> int:
    current_settings = _settings_or_default(settings)
    configure_logging(current_settings.log_level)
    records = fetch_payments_for_date(current_settings, execution_date)
    validated_records = validate_payment_records(records, execution_date.isoformat())
    with connect(current_settings) as conn:
        raw_rows = load_raw_payments(conn, current_settings, execution_date.isoformat(), validated_records)
    LOGGER.info("Raw slice ingested for %s with %s rows", execution_date, raw_rows)
    return raw_rows


def validate_raw_slice(execution_date: date, settings: BatchPipelineSettings | None = None) -> int:
    current_settings = _settings_or_default(settings)
    with connect(current_settings) as conn:
        raw_rows = int(
            fetch_value(
                conn,
                "SELECT COUNT(*) FROM raw_payments WHERE execution_date = %s",
                (execution_date.isoformat(),),
            )
        )
    if raw_rows == 0:
        raise RuntimeError(f"raw_payments slice is empty for {execution_date.isoformat()}")
    LOGGER.info("Raw slice validated for %s with %s rows", execution_date, raw_rows)
    return raw_rows


def build_staging_models(execution_date: date, settings: BatchPipelineSettings | None = None) -> int:
    current_settings = _settings_or_default(settings)
    with connect(current_settings) as conn:
        staged_rows = build_staging_slice(conn, current_settings, execution_date)
    if staged_rows == 0:
        raise RuntimeError(f"stg_payments slice is empty for {execution_date.isoformat()}")
    LOGGER.info("Staging built for %s with %s rows", execution_date, staged_rows)
    return staged_rows


def publish_marts(execution_date: date, settings: BatchPipelineSettings | None = None) -> dict[str, int]:
    current_settings = _settings_or_default(settings)
    with connect(current_settings) as conn:
        mart_rows = build_mart_slices(conn, current_settings, execution_date)
    LOGGER.info("Mart slices published for %s: %s", execution_date, mart_rows)
    return mart_rows


def run_post_publish_checks(
    execution_date: date,
    settings: BatchPipelineSettings | None = None,
) -> dict[str, int]:
    current_settings = _settings_or_default(settings)
    with connect(current_settings) as conn:
        metrics = {
            "raw_rows": int(
                fetch_value(
                    conn,
                    "SELECT COUNT(*) FROM raw_payments WHERE execution_date = %s",
                    (execution_date.isoformat(),),
                )
            ),
            "staged_rows": int(
                fetch_value(
                    conn,
                    "SELECT COUNT(*) FROM stg_payments WHERE payment_date = %s",
                    (execution_date.isoformat(),),
                )
            ),
            "mart_daily_payments": int(
                fetch_value(
                    conn,
                    "SELECT COUNT(*) FROM mart_daily_payments WHERE payment_date = %s",
                    (execution_date.isoformat(),),
                )
            ),
            "mart_revenue_by_country": int(
                fetch_value(
                    conn,
                    "SELECT COUNT(*) FROM mart_revenue_by_country WHERE payment_date = %s",
                    (execution_date.isoformat(),),
                )
            ),
            "mart_customer_payments": int(
                fetch_value(
                    conn,
                    "SELECT COUNT(*) FROM mart_customer_payments WHERE payment_date = %s",
                    (execution_date.isoformat(),),
                )
            ),
            "mart_merchant_performance": int(
                fetch_value(
                    conn,
                    "SELECT COUNT(*) FROM mart_merchant_performance WHERE payment_date = %s",
                    (execution_date.isoformat(),),
                )
            ),
        }

    if metrics["raw_rows"] == 0 or metrics["staged_rows"] == 0:
        raise RuntimeError(f"Slice checks failed for {execution_date.isoformat()}: {metrics}")
    if metrics["mart_daily_payments"] != 1:
        raise RuntimeError(f"mart_daily_payments should contain exactly one row per date: {metrics}")
    if metrics["mart_revenue_by_country"] == 0:
        raise RuntimeError(f"mart_revenue_by_country is empty for {execution_date.isoformat()}")
    LOGGER.info("Post-publish checks passed for %s: %s", execution_date, metrics)
    return metrics


def run_pipeline_for_date(
    execution_date: date,
    settings: BatchPipelineSettings | None = None,
) -> PipelineSummary:
    current_settings = _settings_or_default(settings)
    configure_logging(current_settings.log_level)
    LOGGER.info("Starting batch pipeline for %s", execution_date)

    bootstrap_database(current_settings)
    load_reference_data(current_settings)
    raw_rows = ingest_payments_slice(execution_date, current_settings)
    validate_raw_slice(execution_date, current_settings)
    staged_rows = build_staging_models(execution_date, current_settings)
    mart_rows = publish_marts(execution_date, current_settings)
    run_post_publish_checks(execution_date, current_settings)

    return PipelineSummary(
        execution_date=execution_date.isoformat(),
        raw_rows=raw_rows,
        staged_rows=staged_rows,
        mart_rows=mart_rows,
    )


def run_pipeline_for_range(
    start_date: date,
    end_date: date,
    settings: BatchPipelineSettings | None = None,
) -> list[PipelineSummary]:
    current_settings = _settings_or_default(settings)
    return [run_pipeline_for_date(current_date, current_settings) for current_date in daterange(start_date, end_date)]


def inspect_table(
    table_name: str,
    limit: int,
    settings: BatchPipelineSettings | None = None,
) -> list[dict[str, object]]:
    if table_name not in INSPECTABLE_TABLES:
        raise ValueError(f"Unsupported table for inspection: {table_name}")

    current_settings = _settings_or_default(settings)
    with connect(current_settings) as conn:
        return fetch_rows(
            conn,
            f"SELECT * FROM {table_name} ORDER BY 1, 2 NULLS FIRST LIMIT %s",
            (limit,),
        )

from dataclasses import dataclass


@dataclass(frozen=True)
class BatchPipelineSettings:
    dag_id: str = "payments_daily_elt"
    source_name: str = "partner_payments"
    staging_table: str = "stg_payments"
    mart_table: str = "fct_daily_payments"
    partition_column: str = "business_date"
    primary_key: str = "payment_id"

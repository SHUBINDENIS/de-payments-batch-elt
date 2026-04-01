WITH ranked_payments AS (
    SELECT
        execution_date,
        payment_date,
        payment_id,
        customer_id,
        merchant_id,
        UPPER(country_code) AS country_code,
        currency,
        payment_amount,
        fee_amount,
        status,
        CASE
            WHEN status = 'succeeded' THEN 1
            ELSE 0
        END AS is_successful,
        payment_method,
        created_at,
        updated_at,
        ROW_NUMBER() OVER (
            PARTITION BY payment_id
            ORDER BY updated_at DESC, ingested_at DESC
        ) AS record_rank
    FROM raw_payments
    WHERE execution_date = '__EXECUTION_DATE__'
)
SELECT
    execution_date,
    payment_date,
    payment_id,
    customer_id,
    merchant_id,
    country_code,
    currency,
    payment_amount,
    fee_amount,
    status,
    is_successful,
    payment_method,
    created_at,
    updated_at
FROM ranked_payments
WHERE record_rank = 1;

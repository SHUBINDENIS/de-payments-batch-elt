WITH ranked_source AS (
    SELECT
        payment_id,
        customer_id,
        amount,
        currency,
        payment_method,
        status,
        business_date,
        updated_at,
        ROW_NUMBER() OVER (
            PARTITION BY payment_id
            ORDER BY updated_at DESC
        ) AS row_num
    FROM raw_payments_ingest
    WHERE business_date = :logical_date
)
SELECT
    payment_id,
    customer_id,
    amount,
    currency,
    payment_method,
    status,
    business_date,
    updated_at
FROM ranked_source
WHERE row_num = 1;

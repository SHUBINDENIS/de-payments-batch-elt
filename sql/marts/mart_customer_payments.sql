SELECT
    p.payment_date,
    p.customer_id,
    c.customer_country,
    c.customer_segment,
    COUNT(*) AS payments_total,
    SUM(CASE WHEN p.status = 'succeeded' THEN 1 ELSE 0 END) AS successful_payments,
    ROUND(SUM(CASE WHEN p.status = 'succeeded' THEN p.payment_amount ELSE 0 END), 2) AS successful_amount,
    ROUND(SUM(CASE WHEN p.status = 'failed' THEN p.payment_amount ELSE 0 END), 2) AS failed_amount,
    ROUND(SUM(CASE WHEN p.status = 'succeeded' THEN p.fee_amount ELSE 0 END), 2) AS fee_revenue
FROM stg_payments AS p
JOIN stg_customers AS c
    ON p.customer_id = c.customer_id
WHERE p.payment_date = '__EXECUTION_DATE__'
GROUP BY
    p.payment_date,
    p.customer_id,
    c.customer_country,
    c.customer_segment;

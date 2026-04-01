SELECT
    p.payment_date,
    p.merchant_id,
    m.merchant_name,
    m.merchant_country,
    m.vertical,
    COUNT(*) AS payments_total,
    SUM(CASE WHEN p.status = 'succeeded' THEN 1 ELSE 0 END) AS successful_payments,
    ROUND(AVG(CASE WHEN p.status = 'succeeded' THEN 1.0 ELSE 0.0 END), 4) AS success_rate,
    ROUND(SUM(CASE WHEN p.status = 'succeeded' THEN p.payment_amount ELSE 0 END), 2) AS gross_merchant_value,
    ROUND(SUM(CASE WHEN p.status = 'succeeded' THEN p.fee_amount ELSE 0 END), 2) AS fee_revenue
FROM stg_payments AS p
JOIN stg_merchants AS m
    ON p.merchant_id = m.merchant_id
WHERE p.payment_date = '__EXECUTION_DATE__'
GROUP BY
    p.payment_date,
    p.merchant_id,
    m.merchant_name,
    m.merchant_country,
    m.vertical;

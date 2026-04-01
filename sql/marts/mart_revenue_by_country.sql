SELECT
    payment_date,
    country_code,
    COUNT(*) AS payments_total,
    SUM(CASE WHEN status = 'succeeded' THEN 1 ELSE 0 END) AS successful_payments,
    ROUND(SUM(CASE WHEN status = 'succeeded' THEN payment_amount ELSE 0 END), 2) AS captured_amount,
    ROUND(SUM(CASE WHEN status = 'succeeded' THEN fee_amount ELSE 0 END), 2) AS fee_revenue
FROM stg_payments
WHERE payment_date = '__EXECUTION_DATE__'
GROUP BY payment_date, country_code;

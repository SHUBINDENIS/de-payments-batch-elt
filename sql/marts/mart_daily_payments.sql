SELECT
    payment_date,
    COUNT(*) AS payments_total,
    SUM(CASE WHEN status = 'succeeded' THEN 1 ELSE 0 END) AS successful_payments,
    SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) AS failed_payments,
    SUM(CASE WHEN status = 'refunded' THEN 1 ELSE 0 END) AS refunded_payments,
    ROUND(SUM(payment_amount), 2) AS attempted_amount,
    ROUND(SUM(CASE WHEN status = 'succeeded' THEN payment_amount ELSE 0 END), 2) AS captured_amount,
    ROUND(SUM(CASE WHEN status = 'succeeded' THEN fee_amount ELSE 0 END), 2) AS fee_revenue,
    ROUND(AVG(CASE WHEN status = 'succeeded' THEN 1.0 ELSE 0.0 END), 4) AS success_rate
FROM stg_payments
WHERE payment_date = '__EXECUTION_DATE__'
GROUP BY payment_date;

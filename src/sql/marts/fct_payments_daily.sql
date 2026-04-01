SELECT
    business_date,
    currency,
    COUNT(*) AS payments_total,
    SUM(amount) AS amount_total,
    AVG(CASE WHEN status = 'approved' THEN 1.0 ELSE 0.0 END) AS approval_rate
FROM stg_payments
WHERE business_date = :logical_date
GROUP BY business_date, currency;

SELECT
    customer_id,
    UPPER(customer_country) AS customer_country,
    customer_segment,
    acquired_at,
    is_test_account
FROM seed_customers;

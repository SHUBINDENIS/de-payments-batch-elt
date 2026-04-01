CREATE TABLE IF NOT EXISTS raw_payments (
    execution_date DATE NOT NULL,
    payment_id TEXT NOT NULL,
    payment_date DATE NOT NULL,
    customer_id TEXT NOT NULL,
    merchant_id TEXT NOT NULL,
    country_code TEXT NOT NULL,
    currency TEXT NOT NULL,
    payment_amount NUMERIC(12, 2) NOT NULL,
    fee_amount NUMERIC(12, 2) NOT NULL,
    status TEXT NOT NULL,
    payment_method TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    source_name TEXT NOT NULL,
    raw_payload TEXT NOT NULL,
    ingested_at TIMESTAMP NOT NULL,
    PRIMARY KEY (execution_date, payment_id, updated_at)
);

CREATE TABLE IF NOT EXISTS seed_customers (
    customer_id TEXT PRIMARY KEY,
    customer_country TEXT NOT NULL,
    customer_segment TEXT NOT NULL,
    acquired_at DATE NOT NULL,
    is_test_account BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS seed_merchants (
    merchant_id TEXT PRIMARY KEY,
    merchant_name TEXT NOT NULL,
    merchant_country TEXT NOT NULL,
    vertical TEXT NOT NULL,
    settlement_tier TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS stg_payments (
    execution_date DATE NOT NULL,
    payment_date DATE NOT NULL,
    payment_id TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    merchant_id TEXT NOT NULL,
    country_code TEXT NOT NULL,
    currency TEXT NOT NULL,
    payment_amount NUMERIC(12, 2) NOT NULL,
    fee_amount NUMERIC(12, 2) NOT NULL,
    status TEXT NOT NULL,
    is_successful BOOLEAN NOT NULL,
    payment_method TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    PRIMARY KEY (payment_date, payment_id)
);

CREATE TABLE IF NOT EXISTS stg_customers (
    customer_id TEXT PRIMARY KEY,
    customer_country TEXT NOT NULL,
    customer_segment TEXT NOT NULL,
    acquired_at DATE NOT NULL,
    is_test_account BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS stg_merchants (
    merchant_id TEXT PRIMARY KEY,
    merchant_name TEXT NOT NULL,
    merchant_country TEXT NOT NULL,
    vertical TEXT NOT NULL,
    settlement_tier TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS mart_daily_payments (
    payment_date DATE PRIMARY KEY,
    payments_total INTEGER NOT NULL,
    successful_payments INTEGER NOT NULL,
    failed_payments INTEGER NOT NULL,
    refunded_payments INTEGER NOT NULL,
    attempted_amount NUMERIC(12, 2) NOT NULL,
    captured_amount NUMERIC(12, 2) NOT NULL,
    fee_revenue NUMERIC(12, 2) NOT NULL,
    success_rate NUMERIC(8, 4) NOT NULL
);

CREATE TABLE IF NOT EXISTS mart_revenue_by_country (
    payment_date DATE NOT NULL,
    country_code TEXT NOT NULL,
    payments_total INTEGER NOT NULL,
    successful_payments INTEGER NOT NULL,
    captured_amount NUMERIC(12, 2) NOT NULL,
    fee_revenue NUMERIC(12, 2) NOT NULL,
    PRIMARY KEY (payment_date, country_code)
);

CREATE TABLE IF NOT EXISTS mart_customer_payments (
    payment_date DATE NOT NULL,
    customer_id TEXT NOT NULL,
    customer_country TEXT NOT NULL,
    customer_segment TEXT NOT NULL,
    payments_total INTEGER NOT NULL,
    successful_payments INTEGER NOT NULL,
    successful_amount NUMERIC(12, 2) NOT NULL,
    failed_amount NUMERIC(12, 2) NOT NULL,
    fee_revenue NUMERIC(12, 2) NOT NULL,
    PRIMARY KEY (payment_date, customer_id)
);

CREATE TABLE IF NOT EXISTS mart_merchant_performance (
    payment_date DATE NOT NULL,
    merchant_id TEXT NOT NULL,
    merchant_name TEXT NOT NULL,
    merchant_country TEXT NOT NULL,
    vertical TEXT NOT NULL,
    payments_total INTEGER NOT NULL,
    successful_payments INTEGER NOT NULL,
    success_rate NUMERIC(8, 4) NOT NULL,
    gross_merchant_value NUMERIC(12, 2) NOT NULL,
    fee_revenue NUMERIC(12, 2) NOT NULL,
    PRIMARY KEY (payment_date, merchant_id)
);

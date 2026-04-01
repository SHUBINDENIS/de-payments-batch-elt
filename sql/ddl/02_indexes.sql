CREATE INDEX IF NOT EXISTS idx_raw_payments_execution_date
    ON raw_payments (execution_date);

CREATE INDEX IF NOT EXISTS idx_stg_payments_payment_date
    ON stg_payments (payment_date);

CREATE INDEX IF NOT EXISTS idx_stg_payments_customer
    ON stg_payments (payment_date, customer_id);

CREATE INDEX IF NOT EXISTS idx_stg_payments_merchant
    ON stg_payments (payment_date, merchant_id);

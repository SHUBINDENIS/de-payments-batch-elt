SELECT
    merchant_id,
    merchant_name,
    UPPER(merchant_country) AS merchant_country,
    vertical,
    settlement_tier
FROM seed_merchants;

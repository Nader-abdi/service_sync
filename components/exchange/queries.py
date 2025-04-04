SELECT_MAX_CREATED_AT_EXCHANGE_RATES = """
SELECT MAX(created_at)
FROM exchange_rates;
"""

SELECT_LAST_CREATED_AT_FOR_BOTH_CURRENCIES = """
SELECT created_at
FROM exchange_rates
WHERE currency IN (:incoming_currency, :result_currency)
GROUP BY created_at
HAVING COUNT(id) = 2
ORDER BY id DESC
"""

SELECT_ALL_RATES_QUERY = """
SELECT id, source_currency, currency, rate
FROM exchange_rates
WHERE created_at = :created_at;
"""

SELECT_RATES_QUERY = """
SELECT id, source_currency, currency, rate
FROM exchange_rates
WHERE currency IN (:incoming_currency, :result_currency)
AND created_at = :created_at;
"""

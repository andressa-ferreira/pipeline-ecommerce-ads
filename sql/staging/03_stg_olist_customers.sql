-- Clientes com cidade e UF padronizadas. Uma linha por customer_id.
SELECT
  customer_id,
  customer_unique_id,
  customer_zip_code_prefix AS cep_prefixo,
  LOWER(TRIM(customer_city)) AS cidade,
  UPPER(TRIM(customer_state)) AS uf
FROM raw.olist_customers
WHERE customer_id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY _extraido_em DESC) = 1

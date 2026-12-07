-- Vendedores com cidade e UF padronizadas.
SELECT
  seller_id,
  seller_zip_code_prefix AS cep_prefixo,
  LOWER(TRIM(seller_city)) AS cidade,
  UPPER(TRIM(seller_state)) AS uf
FROM raw.olist_sellers
WHERE seller_id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY seller_id ORDER BY _extraido_em DESC) = 1

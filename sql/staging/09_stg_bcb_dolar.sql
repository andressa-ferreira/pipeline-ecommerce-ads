-- Dólar de venda (SGS 1) com data de verdade e valor em número. Uma linha por dia.
SELECT
  SAFE.PARSE_DATE('%d/%m/%Y', data) AS data,
  SAFE_CAST(REPLACE(valor, ',', '.') AS NUMERIC) AS dolar_venda
FROM raw.bcb_dolar_venda
WHERE SAFE.PARSE_DATE('%d/%m/%Y', data) IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY data ORDER BY _extraido_em DESC) = 1

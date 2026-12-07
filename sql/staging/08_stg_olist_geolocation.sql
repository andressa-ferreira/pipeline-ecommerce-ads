-- A fonte tem milhares de pontos por prefixo de CEP. Aqui fica uma linha por
-- prefixo, com a média das coordenadas, para poder juntar sem multiplicar linhas.
SELECT
  geolocation_zip_code_prefix AS cep_prefixo,
  AVG(SAFE_CAST(geolocation_lat AS FLOAT64)) AS latitude,
  AVG(SAFE_CAST(geolocation_lng AS FLOAT64)) AS longitude,
  COUNT(*) AS qtd_pontos
FROM raw.olist_geolocation
WHERE geolocation_zip_code_prefix IS NOT NULL
GROUP BY geolocation_zip_code_prefix

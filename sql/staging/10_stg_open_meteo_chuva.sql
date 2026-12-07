-- Chuva diária por cidade (reanálise ERA5, não pluviômetro). Uma linha por cidade e dia.
SELECT
  LOWER(TRIM(cidade)) AS cidade,
  UPPER(TRIM(uf)) AS uf,
  SAFE_CAST(latitude AS FLOAT64) AS latitude,
  SAFE_CAST(longitude AS FLOAT64) AS longitude,
  SAFE.PARSE_DATE('%Y-%m-%d', data) AS data,
  SAFE_CAST(precipitacao_mm AS FLOAT64) AS chuva_mm
FROM raw.open_meteo_chuva
WHERE SAFE.PARSE_DATE('%Y-%m-%d', data) IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(cidade)), data ORDER BY _extraido_em DESC) = 1

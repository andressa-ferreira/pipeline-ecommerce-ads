-- Google Ads e Meta Ads no mesmo formato: uma linha por plataforma, campanha e dia.
-- O Google informa custo em micros (1 milhão = 1 real); o Meta já informa em reais.
WITH google AS (
  SELECT
    'google' AS plataforma,
    SAFE.PARSE_DATE('%Y-%m-%d', segments_date) AS data,
    campaign_id AS campanha_id,
    campaign_name AS campanha,
    SAFE_CAST(metrics_impressions AS INT64) AS impressoes,
    SAFE_CAST(metrics_clicks AS INT64) AS cliques,
    SAFE_CAST(metrics_cost_micros AS INT64) / 1000000 AS custo,
    SAFE_CAST(metrics_conversions AS FLOAT64) AS conversoes,
    SAFE_CAST(metrics_conversions_value AS FLOAT64) AS receita,
    _extraido_em
  FROM raw.ads_google
),
meta AS (
  SELECT
    'meta' AS plataforma,
    SAFE.PARSE_DATE('%Y-%m-%d', date_start) AS data,
    campaign_id AS campanha_id,
    campaign_name AS campanha,
    SAFE_CAST(impressions AS INT64) AS impressoes,
    SAFE_CAST(clicks AS INT64) AS cliques,
    SAFE_CAST(spend AS FLOAT64) AS custo,
    SAFE_CAST(purchases AS FLOAT64) AS conversoes,
    SAFE_CAST(purchase_value AS FLOAT64) AS receita,
    _extraido_em
  FROM raw.ads_meta
)
SELECT * EXCEPT (_extraido_em)
FROM (SELECT * FROM google UNION ALL SELECT * FROM meta)
WHERE data IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY plataforma, campanha_id, data ORDER BY _extraido_em DESC) = 1

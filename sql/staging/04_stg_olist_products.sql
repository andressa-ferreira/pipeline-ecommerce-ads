-- Produtos com categoria em português e inglês e medidas como número.
-- Corrige os nomes com erro de digitação da fonte (lenght -> tamanho).
SELECT
  p.product_id,
  LOWER(TRIM(p.product_category_name)) AS categoria,
  COALESCE(LOWER(TRIM(t.product_category_name_english)), 'unknown') AS categoria_en,
  SAFE_CAST(p.product_name_lenght AS INT64) AS nome_tamanho,
  SAFE_CAST(p.product_description_lenght AS INT64) AS descricao_tamanho,
  SAFE_CAST(p.product_photos_qty AS INT64) AS qtd_fotos,
  SAFE_CAST(p.product_weight_g AS FLOAT64) AS peso_g,
  SAFE_CAST(p.product_length_cm AS FLOAT64) AS comprimento_cm,
  SAFE_CAST(p.product_height_cm AS FLOAT64) AS altura_cm,
  SAFE_CAST(p.product_width_cm AS FLOAT64) AS largura_cm
FROM raw.olist_products AS p
LEFT JOIN (
  SELECT LOWER(TRIM(product_category_name)) AS product_category_name, product_category_name_english
  FROM raw.olist_category_translation
  WHERE product_category_name IS NOT NULL
  QUALIFY ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(product_category_name)) ORDER BY _extraido_em DESC) = 1
) AS t ON LOWER(TRIM(p.product_category_name)) = t.product_category_name
WHERE p.product_id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY p.product_id ORDER BY p._extraido_em DESC) = 1

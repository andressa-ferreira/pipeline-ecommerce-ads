-- Avaliações. O review_id se repete na fonte (mesma avaliação ligada a pedidos
-- diferentes), então a chave é review_id + order_id.
SELECT
  review_id,
  order_id,
  SAFE_CAST(review_score AS INT64) AS nota,
  NULLIF(TRIM(review_comment_title), '') AS titulo,
  NULLIF(TRIM(review_comment_message), '') AS comentario,
  SAFE.PARSE_DATETIME('%Y-%m-%d %H:%M:%S', review_creation_date) AS criada_em,
  SAFE.PARSE_DATETIME('%Y-%m-%d %H:%M:%S', review_answer_timestamp) AS respondida_em
FROM raw.olist_order_reviews
WHERE review_id IS NOT NULL AND order_id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY review_id, order_id ORDER BY _extraido_em DESC) = 1

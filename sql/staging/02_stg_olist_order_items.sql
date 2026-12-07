-- Itens dos pedidos com preço e frete como número. Uma linha por item.
SELECT
  order_id,
  SAFE_CAST(order_item_id AS INT64) AS item_numero,
  product_id,
  seller_id,
  SAFE.PARSE_DATETIME('%Y-%m-%d %H:%M:%S', shipping_limit_date) AS limite_envio_em,
  SAFE_CAST(price AS NUMERIC) AS preco,
  SAFE_CAST(freight_value AS NUMERIC) AS frete
FROM raw.olist_order_items
WHERE order_id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id, order_item_id ORDER BY _extraido_em DESC) = 1

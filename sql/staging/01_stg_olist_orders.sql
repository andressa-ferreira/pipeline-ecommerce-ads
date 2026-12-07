-- Pedidos com tipos corrigidos. Uma linha por pedido.
-- Os horários da Olist são locais, sem fuso: por isso DATETIME, e não TIMESTAMP.
SELECT
  order_id,
  customer_id,
  LOWER(TRIM(order_status)) AS status,
  SAFE.PARSE_DATETIME('%Y-%m-%d %H:%M:%S', order_purchase_timestamp) AS comprado_em,
  SAFE.PARSE_DATETIME('%Y-%m-%d %H:%M:%S', order_approved_at) AS aprovado_em,
  SAFE.PARSE_DATETIME('%Y-%m-%d %H:%M:%S', order_delivered_carrier_date) AS postado_em,
  SAFE.PARSE_DATETIME('%Y-%m-%d %H:%M:%S', order_delivered_customer_date) AS entregue_em,
  SAFE.PARSE_DATETIME('%Y-%m-%d %H:%M:%S', order_estimated_delivery_date) AS prazo_prometido_em
FROM raw.olist_orders
WHERE order_id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY _extraido_em DESC) = 1

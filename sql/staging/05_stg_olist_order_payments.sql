-- Pagamentos do pedido. Um pedido pode ter vários (cartão + voucher, por exemplo).
SELECT
  order_id,
  SAFE_CAST(payment_sequential AS INT64) AS pagamento_numero,
  LOWER(TRIM(payment_type)) AS forma_pagamento,
  SAFE_CAST(payment_installments AS INT64) AS parcelas,
  SAFE_CAST(payment_value AS NUMERIC) AS valor
FROM raw.olist_order_payments
WHERE order_id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id, payment_sequential ORDER BY _extraido_em DESC) = 1

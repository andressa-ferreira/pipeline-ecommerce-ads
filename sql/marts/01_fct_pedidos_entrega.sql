-- Uma linha por pedido, com prazo prometido x entrega real.
-- Atraso e "no prazo" comparam DATAS: o prazo da Olist vem sempre à meia-noite,
-- então entregar no próprio dia do prazo conta como no prazo.
-- As métricas de entrega ficam NULL para pedidos ainda não entregues.
-- chuva_entrega_mm só existe para as 10 cidades com mais pedidos.
WITH itens AS (
  SELECT
    order_id,
    COUNT(*) AS qtd_itens,
    SUM(preco) AS valor_itens,
    SUM(frete) AS valor_frete
  FROM staging.stg_olist_order_items
  GROUP BY order_id
),
avaliacao AS (
  SELECT order_id, AVG(nota) AS nota_media
  FROM staging.stg_olist_order_reviews
  GROUP BY order_id
)
SELECT
  o.order_id,
  o.customer_id,
  c.cidade,
  c.uf,
  o.status,
  o.comprado_em,
  o.entregue_em,
  o.prazo_prometido_em,
  DATE_DIFF(DATE(o.prazo_prometido_em), DATE(o.comprado_em), DAY) AS prazo_prometido_dias,
  DATE_DIFF(DATE(o.entregue_em), DATE(o.comprado_em), DAY) AS entrega_real_dias,
  DATE_DIFF(DATE(o.entregue_em), DATE(o.prazo_prometido_em), DAY) AS atraso_dias,
  CASE
    WHEN o.entregue_em IS NULL THEN NULL
    ELSE DATE(o.entregue_em) <= DATE(o.prazo_prometido_em)
  END AS entregue_no_prazo,
  i.qtd_itens,
  i.valor_itens,
  i.valor_frete,
  a.nota_media,
  ch.chuva_mm AS chuva_entrega_mm,
  cal.eh_feriado AS entrega_em_feriado
FROM staging.stg_olist_orders AS o
LEFT JOIN staging.stg_olist_customers AS c ON c.customer_id = o.customer_id
LEFT JOIN itens AS i ON i.order_id = o.order_id
LEFT JOIN avaliacao AS a ON a.order_id = o.order_id
LEFT JOIN staging.stg_open_meteo_chuva AS ch
  ON ch.cidade = c.cidade AND ch.uf = c.uf AND ch.data = DATE(o.entregue_em)
LEFT JOIN staging.stg_calendario AS cal ON cal.data = DATE(o.entregue_em)

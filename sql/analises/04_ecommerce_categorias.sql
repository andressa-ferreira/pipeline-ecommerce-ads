-- E-commerce: quais categorias geram mais receita?
SELECT
  p.categoria_en AS categoria,
  COUNT(DISTINCT i.order_id) AS pedidos,
  ROUND(SUM(i.preco)) AS receita,
  ROUND(AVG(i.preco), 1) AS preco_medio_item,
  ROUND(SUM(i.frete) / SUM(i.preco) * 100, 1) AS frete_pct_da_receita
FROM staging.stg_olist_order_items AS i
JOIN staging.stg_olist_products AS p ON p.product_id = i.product_id
GROUP BY categoria
ORDER BY receita DESC
LIMIT 10

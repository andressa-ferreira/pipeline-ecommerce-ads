-- E-commerce: como as vendas evoluem mês a mês?
SELECT
  FORMAT_DATE('%Y-%m', data) AS mes,
  SUM(pedidos) AS pedidos,
  ROUND(SUM(receita)) AS receita,
  ROUND(SAFE_DIVIDE(SUM(receita), SUM(pedidos)), 1) AS ticket_medio
FROM marts.fct_marketing_vendas_dia
GROUP BY mes
ORDER BY mes

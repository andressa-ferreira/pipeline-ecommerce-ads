-- E-commerce: como as vendas evoluem mês a mês?
-- Meses com menos de 100 pedidos ficam de fora: são as pontas incompletas do dataset (2016-09, 2016-12, 2018-09, 2018-10).
SELECT
  FORMAT_DATE('%Y-%m', data) AS mes,
  SUM(pedidos) AS pedidos,
  ROUND(SUM(receita)) AS receita,
  ROUND(SAFE_DIVIDE(SUM(receita), SUM(pedidos)), 1) AS ticket_medio
FROM marts.fct_marketing_vendas_dia
GROUP BY mes
HAVING SUM(pedidos) >= 100
ORDER BY mes

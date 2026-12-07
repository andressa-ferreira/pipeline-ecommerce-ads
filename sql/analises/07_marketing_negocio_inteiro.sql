-- Marketing: o investimento compensa olhando o negócio todo, não só o que o anúncio atribui a si?
-- CAC e ROAS "blended" dividem pelo total de pedidos e de receita do trimestre.
-- Os anúncios são simulados, então o valor está no método, não nos números.
-- Trimestres com menos de 100 pedidos ficam de fora (pontas incompletas do dataset).
SELECT
  CONCAT(CAST(EXTRACT(YEAR FROM data) AS STRING), '-T', CAST(EXTRACT(QUARTER FROM data) AS STRING)) AS trimestre,
  SUM(pedidos) AS pedidos,
  ROUND(SUM(receita)) AS receita,
  ROUND(SUM(custo_total)) AS custo_anuncios,
  ROUND(SAFE_DIVIDE(SUM(custo_total), SUM(pedidos)), 2) AS cac_blended,
  ROUND(SAFE_DIVIDE(SUM(receita), SUM(custo_total)), 2) AS roas_blended,
  ROUND(SAFE_DIVIDE(SUM(conversoes_anuncios), SUM(pedidos)) * 100, 1) AS pct_pedidos_dos_anuncios
FROM marts.fct_marketing_vendas_dia
GROUP BY trimestre
HAVING SUM(pedidos) >= 100
ORDER BY trimestre

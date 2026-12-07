-- Marketing: qual campanha entrega mais retorno por real investido?
-- Razões calculadas sobre os totais (soma de cliques / soma de impressões), não média de médias diárias.
SELECT
  plataforma,
  campanha,
  ROUND(SUM(custo)) AS custo,
  SUM(cliques) AS cliques,
  ROUND(SAFE_DIVIDE(SUM(cliques), SUM(impressoes)) * 100, 2) AS ctr_pct,
  ROUND(SAFE_DIVIDE(SUM(custo), SUM(cliques)), 2) AS cpc,
  ROUND(SAFE_DIVIDE(SUM(custo), SUM(conversoes)), 2) AS cpa,
  ROUND(SAFE_DIVIDE(SUM(receita), SUM(custo)), 2) AS roas
FROM marts.fct_campanhas_dia
GROUP BY plataforma, campanha
ORDER BY roas DESC

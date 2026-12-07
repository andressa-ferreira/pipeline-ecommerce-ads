-- Logística: em dia de chuva a entrega atrasa mais?
-- Só as 10 cidades com clima. Chuva vem de reanálise (ERA5), não de pluviômetro,
-- e o dia da entrega é o dia em que o pedido chegou: serve para ver associação, não causa.
SELECT
  IF(chuva_entrega_mm >= 10, 'dia com chuva (>= 10 mm)', 'sem chuva relevante') AS dia_da_entrega,
  COUNT(*) AS pedidos,
  ROUND(AVG(IF(entregue_no_prazo, 1, 0)) * 100, 1) AS pct_no_prazo,
  ROUND(AVG(nota_media), 2) AS nota_media
FROM marts.fct_pedidos_entrega
WHERE chuva_entrega_mm IS NOT NULL AND entregue_no_prazo IS NOT NULL
GROUP BY dia_da_entrega
ORDER BY dia_da_entrega

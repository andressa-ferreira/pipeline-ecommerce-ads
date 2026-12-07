-- Logística: quais estados têm mais atraso na entrega?
-- Só estados com pelo menos 500 pedidos entregues, para não tirar conclusão de amostra pequena.
SELECT
  uf,
  COUNT(*) AS pedidos_entregues,
  ROUND(AVG(IF(entregue_no_prazo, 1, 0)) * 100, 1) AS pct_no_prazo,
  ROUND(AVG(prazo_prometido_dias), 1) AS prazo_prometido_medio_dias,
  ROUND(AVG(entrega_real_dias), 1) AS entrega_real_media_dias,
  ROUND(AVG(nota_media), 2) AS nota_media
FROM marts.fct_pedidos_entrega
WHERE entregue_no_prazo IS NOT NULL AND uf IS NOT NULL
GROUP BY uf
HAVING COUNT(*) >= 500
ORDER BY pct_no_prazo ASC
LIMIT 10

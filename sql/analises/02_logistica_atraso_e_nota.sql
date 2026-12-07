-- Logística: quanto o atraso pesa na avaliação do cliente?
-- "1 a 3 dias" quer dizer entregue de 1 a 3 dias depois do prazo prometido.
SELECT
  CASE
    WHEN atraso_dias <= 0 THEN '1. no prazo'
    WHEN atraso_dias <= 3 THEN '2. 1 a 3 dias de atraso'
    WHEN atraso_dias <= 7 THEN '3. 4 a 7 dias de atraso'
    ELSE '4. mais de 7 dias de atraso'
  END AS situacao,
  COUNT(*) AS pedidos,
  ROUND(AVG(nota_media), 2) AS nota_media,
  ROUND(COUNTIF(nota_media <= 2) / COUNT(*) * 100, 1) AS pct_notas_1_ou_2
FROM marts.fct_pedidos_entrega
WHERE atraso_dias IS NOT NULL AND nota_media IS NOT NULL
GROUP BY situacao
ORDER BY situacao

-- Uma linha por dia com pedido: investimento em anúncios x vendas totais.
-- CAC e ROAS "blended" usam TODAS as vendas do dia, não só as atribuídas a anúncio.
-- O dólar repete o último valor conhecido nos dias sem cotação (fim de semana, feriado).
WITH vendas AS (
  SELECT
    DATE(o.comprado_em) AS data,
    COUNT(DISTINCT o.order_id) AS pedidos,
    SUM(i.preco) AS receita
  FROM staging.stg_olist_orders AS o
  LEFT JOIN staging.stg_olist_order_items AS i ON i.order_id = o.order_id
  WHERE o.comprado_em IS NOT NULL
  GROUP BY data
),
anuncios AS (
  SELECT
    data,
    SUM(custo) AS custo_total,
    SUM(IF(plataforma = 'google', custo, 0)) AS custo_google,
    SUM(IF(plataforma = 'meta', custo, 0)) AS custo_meta,
    SUM(conversoes) AS conversoes_anuncios,
    SUM(receita) AS receita_anuncios
  FROM staging.stg_anuncios
  GROUP BY data
),
dolar_dia AS (
  SELECT
    cal.data,
    LAST_VALUE(d.dolar_venda IGNORE NULLS) OVER (ORDER BY cal.data) AS dolar_venda
  FROM staging.stg_calendario AS cal
  LEFT JOIN staging.stg_bcb_dolar AS d ON d.data = cal.data
)
SELECT
  v.data,
  cal.dia_semana,
  cal.fim_de_semana,
  cal.eh_feriado,
  cal.feriado,
  v.pedidos,
  v.receita,
  a.custo_total,
  a.custo_google,
  a.custo_meta,
  a.conversoes_anuncios,
  a.receita_anuncios,
  SAFE_DIVIDE(a.custo_total, v.pedidos) AS cac_blended,
  SAFE_DIVIDE(v.receita, a.custo_total) AS roas_blended,
  SAFE_DIVIDE(a.conversoes_anuncios, v.pedidos) AS participacao_anuncios,
  dd.dolar_venda
FROM vendas AS v
LEFT JOIN anuncios AS a ON a.data = v.data
LEFT JOIN staging.stg_calendario AS cal ON cal.data = v.data
LEFT JOIN dolar_dia AS dd ON dd.data = v.data

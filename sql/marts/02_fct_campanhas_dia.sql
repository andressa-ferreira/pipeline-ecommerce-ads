-- Uma linha por plataforma, campanha e dia, com as métricas de mídia paga.
-- Divisão por zero vira NULL (dia sem clique não tem CPC).
SELECT
  a.plataforma,
  a.campanha_id,
  a.campanha,
  a.data,
  cal.dia_semana,
  cal.fim_de_semana,
  cal.eh_feriado,
  a.impressoes,
  a.cliques,
  a.custo,
  a.conversoes,
  a.receita,
  SAFE_DIVIDE(a.cliques, a.impressoes) AS ctr,
  SAFE_DIVIDE(a.custo, a.cliques) AS cpc,
  SAFE_DIVIDE(a.conversoes, a.cliques) AS taxa_conversao,
  SAFE_DIVIDE(a.custo, a.conversoes) AS cpa,
  SAFE_DIVIDE(a.receita, a.custo) AS roas
FROM staging.stg_anuncios AS a
LEFT JOIN staging.stg_calendario AS cal ON cal.data = a.data

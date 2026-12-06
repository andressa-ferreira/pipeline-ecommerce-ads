"""Consultas na camada bruta da Olist que definem o que buscar nas APIs."""

from datetime import date

import pandas as pd

SQL_PERIODO = """
SELECT MIN(SUBSTR(order_purchase_timestamp, 1, 10)) AS inicio,
       MAX(SUBSTR(order_purchase_timestamp, 1, 10)) AS fim
FROM `{projeto}.raw.olist_orders`
"""

# Cidades com mais pedidos, com a latitude e a longitude médias dos CEPs
# dessas cidades (a ligação é pelo prefixo do CEP, porque os nomes de cidade
# na tabela de geolocalização têm muitas variações de grafia).
SQL_CIDADES = """
WITH pedidos_por_cidade AS (
  SELECT c.customer_city AS cidade, c.customer_state AS uf, COUNT(*) AS pedidos
  FROM `{projeto}.raw.olist_orders` o
  JOIN `{projeto}.raw.olist_customers` c ON c.customer_id = o.customer_id
  GROUP BY cidade, uf
  ORDER BY pedidos DESC
  LIMIT {quantas}
),
cep_da_cidade AS (
  SELECT DISTINCT customer_city AS cidade, customer_state AS uf,
         customer_zip_code_prefix AS cep
  FROM `{projeto}.raw.olist_customers`
)
SELECT t.cidade, t.uf, t.pedidos,
       AVG(CAST(g.geolocation_lat AS FLOAT64)) AS latitude,
       AVG(CAST(g.geolocation_lng AS FLOAT64)) AS longitude
FROM pedidos_por_cidade t
JOIN cep_da_cidade c ON c.cidade = t.cidade AND c.uf = t.uf
JOIN `{projeto}.raw.olist_geolocation` g ON g.geolocation_zip_code_prefix = c.cep
GROUP BY t.cidade, t.uf, t.pedidos
ORDER BY t.pedidos DESC
"""


def periodo_olist(client) -> tuple[date, date]:
    """Primeira e última data de compra dos pedidos da Olist."""
    sql = SQL_PERIODO.format(projeto=client.project)
    linha = next(iter(client.query(sql).result()))
    return date.fromisoformat(linha.inicio), date.fromisoformat(linha.fim)


def cidades_principais(client, quantas: int = 10) -> pd.DataFrame:
    """As cidades com mais pedidos, com coordenadas, em ordem decrescente."""
    sql = SQL_CIDADES.format(projeto=client.project, quantas=quantas)
    linhas = [dict(linha.items()) for linha in client.query(sql).result()]
    return pd.DataFrame(linhas)


SQL_PEDIDOS_DIA = """
SELECT SUBSTR(o.order_purchase_timestamp, 1, 10) AS data,
       COUNT(DISTINCT o.order_id) AS pedidos,
       SAFE_DIVIDE(SUM(CAST(i.price AS FLOAT64)), COUNT(DISTINCT o.order_id)) AS ticket_medio
FROM `{projeto}.raw.olist_orders` o
LEFT JOIN `{projeto}.raw.olist_order_items` i ON i.order_id = o.order_id
GROUP BY data
ORDER BY data
"""


def pedidos_por_dia(client) -> pd.DataFrame:
    """Pedidos e ticket médio (R$) por dia de compra, para calibrar os anúncios."""
    sql = SQL_PEDIDOS_DIA.format(projeto=client.project)
    linhas = [dict(linha.items()) for linha in client.query(sql).result()]
    df = pd.DataFrame(linhas)
    df["ticket_medio"] = df["ticket_medio"].fillna(df["ticket_medio"].mean())
    return df

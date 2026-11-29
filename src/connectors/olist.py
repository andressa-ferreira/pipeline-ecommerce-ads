"""Conector da Olist: lê os CSV da pasta data/ sem alterar os valores."""

import logging

import pandas as pd

from src.config import DATA_DIR

log = logging.getLogger(__name__)

# arquivo CSV -> tabela na camada bruta (dataset raw)
ARQUIVOS = {
    "olist_customers_dataset.csv": "olist_customers",
    "olist_geolocation_dataset.csv": "olist_geolocation",
    "olist_orders_dataset.csv": "olist_orders",
    "olist_order_items_dataset.csv": "olist_order_items",
    "olist_order_payments_dataset.csv": "olist_order_payments",
    "olist_order_reviews_dataset.csv": "olist_order_reviews",
    "olist_products_dataset.csv": "olist_products",
    "olist_sellers_dataset.csv": "olist_sellers",
    "product_category_name_translation.csv": "olist_category_translation",
}


def ler_csv(nome_arquivo: str) -> pd.DataFrame:
    """Lê um CSV com todas as colunas como texto.

    Na camada bruta os dados ficam como chegaram. Os tipos (datas, números)
    são convertidos na camada tratada. Só campo vazio vira nulo.
    """
    caminho = DATA_DIR / nome_arquivo
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    df = pd.read_csv(
        caminho,
        dtype=str,
        keep_default_na=False,
        na_values=[""],
        encoding="utf-8",
    )
    log.info("Lido %s: %d linhas, %d colunas", nome_arquivo, len(df), len(df.columns))
    return df
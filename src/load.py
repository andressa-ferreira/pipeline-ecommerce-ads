"""Carga de dados na camada bruta do BigQuery."""

import logging

import pandas as pd
from google.api_core.exceptions import NotFound
from google.cloud import bigquery

from src.config import PROJECT_ID

log = logging.getLogger(__name__)


def criar_cliente() -> bigquery.Client:
    return bigquery.Client(project=PROJECT_ID)


def preparar_raw(df: pd.DataFrame, origem: str):
    """Acrescenta as colunas de controle e monta o esquema da tabela."""
    schema = [bigquery.SchemaField(coluna, "STRING") for coluna in df.columns]
    df = df.copy()
    df["_extraido_em"] = pd.Timestamp.now(tz="UTC")
    df["_origem"] = origem
    schema.append(bigquery.SchemaField("_extraido_em", "TIMESTAMP"))
    schema.append(bigquery.SchemaField("_origem", "STRING"))
    return df, schema


def carregar_raw(client, df, tabela, origem, dataset="raw", substituir=True) -> int:
    """Grava o DataFrame em dataset.tabela com um job de carga.

    substituir=True (padrão): troca o conteúdo da tabela (WRITE_TRUNCATE).
    Rodar duas vezes dá o mesmo resultado, sem duplicar linhas.

    substituir=False: acrescenta ao final (WRITE_APPEND). Quem chama deve
    enviar só dados novos, para não duplicar.
    """
    df, schema = preparar_raw(df, origem)
    modo = (
        bigquery.WriteDisposition.WRITE_TRUNCATE
        if substituir
        else bigquery.WriteDisposition.WRITE_APPEND
    )
    job_config = bigquery.LoadJobConfig(schema=schema, write_disposition=modo)
    destino = f"{client.project}.{dataset}.{tabela}"
    job = client.load_table_from_dataframe(df, destino, job_config=job_config)
    job.result()

    if job.output_rows != len(df):
        raise RuntimeError(
            f"{destino}: {len(df)} linhas enviadas, {job.output_rows} gravadas"
        )
    return job.output_rows


def ultima_data(client, tabela, coluna, formato="%d/%m/%Y", dataset="raw"):
    """Maior data já carregada na tabela, ou None se ela não existe ou está vazia.

    É a marca d'água da extração incremental: a próxima busca começa no dia seguinte.
    """
    sql = (
        f"SELECT MAX(PARSE_DATE('{formato}', {coluna})) AS ultima "
        f"FROM `{client.project}.{dataset}.{tabela}`"
    )
    try:
        linha = next(iter(client.query(sql).result()))
    except NotFound:
        return None
    return linha.ultima
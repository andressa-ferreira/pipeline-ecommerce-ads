"""Carga de dados na camada bruta do BigQuery."""

import logging

import pandas as pd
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


def carregar_raw(client, df, tabela, origem, dataset="raw") -> int:
    """Grava o DataFrame em dataset.tabela, substituindo o conteúdo anterior.

    Usa um job de carga com WRITE_TRUNCATE: rodar duas vezes dá o mesmo
    resultado, sem duplicar linhas.
    """
    df, schema = preparar_raw(df, origem)
    job_config = bigquery.LoadJobConfig(
        schema=schema,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )
    destino = f"{client.project}.{dataset}.{tabela}"
    job = client.load_table_from_dataframe(df, destino, job_config=job_config)
    job.result()

    if job.output_rows != len(df):
        raise RuntimeError(
            f"{destino}: {len(df)} linhas enviadas, {job.output_rows} gravadas"
        )
    return job.output_rows
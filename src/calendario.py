"""Tabela de calendário com feriados nacionais, gravada em staging.stg_calendario.

Uso: python -m src.calendario
"""

import logging
from datetime import date

import holidays
import pandas as pd
from google.cloud import bigquery

from src.load import criar_cliente
from src.referencias import periodo_olist

log = logging.getLogger("pipeline")


def montar_calendario(inicio: date, fim: date) -> pd.DataFrame:
    """Uma linha por dia, de inicio a fim, com dia da semana e feriado nacional."""
    feriados = holidays.Brazil(years=range(inicio.year, fim.year + 1), language="pt_BR")
    dias = pd.date_range(inicio, fim, freq="D")
    df = pd.DataFrame({"data": dias.date})
    df["ano"] = dias.year
    df["mes"] = dias.month
    df["dia_semana"] = dias.dayofweek + 1  # 1 = segunda ... 7 = domingo
    df["fim_de_semana"] = dias.dayofweek >= 5
    df["feriado"] = [feriados.get(d) for d in df["data"]]
    df["eh_feriado"] = df["feriado"].notna()
    return df


def gravar(client, df: pd.DataFrame, tabela: str = "stg_calendario") -> int:
    destino = f"{client.project}.staging.{tabela}"
    schema = [
        bigquery.SchemaField("data", "DATE"),
        bigquery.SchemaField("ano", "INT64"),
        bigquery.SchemaField("mes", "INT64"),
        bigquery.SchemaField("dia_semana", "INT64"),
        bigquery.SchemaField("fim_de_semana", "BOOL"),
        bigquery.SchemaField("feriado", "STRING"),
        bigquery.SchemaField("eh_feriado", "BOOL"),
    ]
    config = bigquery.LoadJobConfig(
        schema=schema, write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE
    )
    job = client.load_table_from_dataframe(df, destino, job_config=config)
    job.result()
    if job.output_rows != len(df):
        raise RuntimeError(f"{tabela}: enviadas {len(df)} linhas, gravadas {job.output_rows}")
    return job.output_rows


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    client = criar_cliente()
    inicio, fim = periodo_olist(client)
    # Do 1º de janeiro do primeiro ano ao 31 de dezembro do último ano do período.
    df = montar_calendario(date(inicio.year, 1, 1), date(fim.year, 12, 31))
    linhas = gravar(client, df)
    log.info("staging.stg_calendario: %d linhas (%s a %s)", linhas, df["data"].min(), df["data"].max())


if __name__ == "__main__":
    main()

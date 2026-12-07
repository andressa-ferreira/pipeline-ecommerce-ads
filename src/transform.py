"""Executa os arquivos SQL de uma camada e grava cada resultado como tabela.

Uso: python -m src.transform staging
     python -m src.transform staging --tabela stg_olist_orders

Cada arquivo sql/<camada>/NN_nome.sql vira a tabela <camada>.nome. A tabela é
substituída por inteiro (WRITE_TRUNCATE), então rodar duas vezes dá o mesmo
resultado. Os arquivos rodam em ordem alfabética: o prefixo numérico define
a ordem.
"""

import argparse
import logging
import re
import time
from pathlib import Path

from google.cloud import bigquery

from src.config import BASE_DIR
from src.load import criar_cliente

log = logging.getLogger("transform")

SQL_DIR = BASE_DIR / "sql"
CAMADAS = ["staging", "marts"]


def nome_da_tabela(arquivo: Path) -> str:
    """01_stg_olist_orders.sql -> stg_olist_orders"""
    return re.sub(r"^\d+_", "", arquivo.stem)


def executar_camada(client, camada: str, so_tabela: str | None = None) -> None:
    arquivos = sorted((SQL_DIR / camada).glob("*.sql"))
    if not arquivos:
        raise FileNotFoundError(f"Nenhum arquivo .sql em {SQL_DIR / camada}")

    executadas = 0
    for arquivo in arquivos:
        tabela = nome_da_tabela(arquivo)
        if so_tabela and tabela != so_tabela:
            continue
        destino = f"{client.project}.{camada}.{tabela}"
        job_config = bigquery.QueryJobConfig(
            destination=destino,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        )
        inicio = time.perf_counter()
        job = client.query(arquivo.read_text(encoding="utf-8"), job_config=job_config)
        linhas = job.result().total_rows
        log.info("%s.%s: %d linhas (%.1fs)", camada, tabela, linhas, time.perf_counter() - inicio)
        executadas += 1

    if executadas == 0:
        raise ValueError(f"Tabela {so_tabela!r} não encontrada em sql/{camada}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Executa as transformações SQL")
    parser.add_argument("camada", choices=CAMADAS)
    parser.add_argument("--tabela", help="roda só esta tabela (nome sem o prefixo numérico)")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    executar_camada(criar_cliente(), args.camada, args.tabela)


if __name__ == "__main__":
    main()

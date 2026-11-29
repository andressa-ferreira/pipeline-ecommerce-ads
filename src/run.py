"""Ponto de entrada do pipeline.

Uso: python -m src.run --fonte olist
"""

import argparse
import logging
import time

from src.connectors import olist
from src.load import carregar_raw, criar_cliente

log = logging.getLogger("pipeline")


def rodar_olist(client) -> None:
    for arquivo, tabela in olist.ARQUIVOS.items():
        inicio = time.perf_counter()
        df = olist.ler_csv(arquivo)
        linhas = carregar_raw(client, df, tabela, origem=arquivo)
        log.info(
            "raw.%s: %d linhas gravadas (%.1fs)",
            tabela,
            linhas,
            time.perf_counter() - inicio,
        )


FONTES = {"olist": rodar_olist}


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline de e-commerce e anúncios")
    parser.add_argument("--fonte", choices=list(FONTES), required=True)
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    client = criar_cliente()
    FONTES[args.fonte](client)


if __name__ == "__main__":
    main()
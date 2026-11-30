"""Ponto de entrada do pipeline.

Uso: python -m src.run --fonte olist
     python -m src.run --fonte bcb
"""

import argparse
import logging
import time
from datetime import date, timedelta

from src.connectors import bcb, olist
from src.load import carregar_raw, criar_cliente, ultima_data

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


def rodar_bcb(client) -> None:
    """Busca o dólar dos dias que faltam, até ontem, e acrescenta em raw."""
    tabela = "bcb_dolar_venda"
    ontem = date.today() - timedelta(days=1)
    ultima = ultima_data(client, tabela, "data")
    inicio = ultima + timedelta(days=1) if ultima else bcb.INICIO_HISTORICO
    log.info("BCB: última data carregada = %s; buscando de %s a %s", ultima, inicio, ontem)

    df = bcb.buscar_dolar(inicio, ontem)
    if df.empty:
        log.info("BCB: sem dias novos, nada a carregar")
        return
    linhas = carregar_raw(client, df, tabela, origem="bcb_sgs_1", substituir=False)
    log.info("raw.%s: %d linhas acrescentadas", tabela, linhas)


FONTES = {"olist": rodar_olist, "bcb": rodar_bcb}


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
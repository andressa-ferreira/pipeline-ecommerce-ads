"""Ponto de entrada do pipeline.

Uso: python -m src.run --fonte olist
     python -m src.run --fonte bcb
     python -m src.run --fonte clima
     python -m src.run --fonte anuncios
"""

import argparse
import logging
import time
from datetime import date, timedelta

from src.connectors import ads_simulados, bcb, olist, open_meteo
from src.load import carregar_raw, criar_cliente, ultima_data
from src.referencias import cidades_principais, pedidos_por_dia, periodo_olist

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


def rodar_clima(client) -> None:
    """Busca a chuva das cidades com mais pedidos, no período da Olist.

    A Olist é histórica, então a tabela inteira é substituída: rodar duas
    vezes dá o mesmo resultado.
    """
    inicio, fim = periodo_olist(client)
    cidades = cidades_principais(client)
    if cidades.empty:
        raise RuntimeError("Nenhuma cidade encontrada. A carga da Olist em raw foi feita?")
    log.info("Clima: %d cidades, de %s a %s", len(cidades), inicio, fim)

    df = open_meteo.buscar_chuva(cidades, inicio, fim)
    linhas = carregar_raw(client, df, "open_meteo_chuva", origem="open_meteo_archive")
    log.info("raw.open_meteo_chuva: %d linhas gravadas", linhas)


def rodar_anuncios(client) -> None:
    """Gera os anúncios simulados no ritmo dos pedidos da Olist.

    Como a Olist é histórica, as tabelas são substituídas por inteiro. A
    semente é fixa: rodar duas vezes grava exatamente os mesmos números.
    """
    pedidos = pedidos_por_dia(client)
    if pedidos.empty:
        raise RuntimeError("Sem pedidos em raw. A carga da Olist foi feita?")
    log.info("Anúncios: %d dias de pedidos, %s a %s", len(pedidos), pedidos["data"].min(), pedidos["data"].max())

    for tabela, df in ads_simulados.gerar(pedidos).items():
        linhas = carregar_raw(client, df, tabela, origem="ads_simulados")
        log.info("raw.%s: %d linhas gravadas", tabela, linhas)


FONTES = {
    "olist": rodar_olist,
    "bcb": rodar_bcb,
    "clima": rodar_clima,
    "anuncios": rodar_anuncios,
}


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

"""Conector do Banco Central: cotação diária do dólar (série SGS 1, venda)."""

import logging
import time
from datetime import date, timedelta

import pandas as pd
import requests

log = logging.getLogger(__name__)

URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{serie}/dados"
SERIE_DOLAR_VENDA = 1
INICIO_HISTORICO = date(2016, 1, 1)

TIMEOUT_SEGUNDOS = 30
MAX_TENTATIVAS = 4
# A API aceita no máximo 10 anos por consulta; usamos 5 para ter folga.
ANOS_POR_CONSULTA = 5


def _get_json(url: str, params: dict):
    """GET com timeout e novas tentativas com espera crescente (2s, 4s, 8s)."""
    for tentativa in range(1, MAX_TENTATIVAS + 1):
        try:
            resposta = requests.get(url, params=params, timeout=TIMEOUT_SEGUNDOS)
            if resposta.status_code == 404:
                # Esta API responde 404 quando não há cotação no período
                # (fim de semana, feriado ou dia ainda não publicado).
                log.info("BCB: sem dados em %s a %s", params["dataInicial"], params["dataFinal"])
                return []
            resposta.raise_for_status()
            return resposta.json()
        except (requests.RequestException, ValueError) as erro:
            if tentativa == MAX_TENTATIVAS:
                raise
            espera = 2**tentativa
            log.warning(
                "Falha na tentativa %d/%d (%s). Nova tentativa em %ds",
                tentativa,
                MAX_TENTATIVAS,
                erro,
                espera,
            )
            time.sleep(espera)


def janelas(inicio: date, fim: date):
    """Divide [inicio, fim] em intervalos de até ANOS_POR_CONSULTA anos."""
    atual = inicio
    while atual <= fim:
        fim_janela = min(atual + timedelta(days=365 * ANOS_POR_CONSULTA - 1), fim)
        yield atual, fim_janela
        atual = fim_janela + timedelta(days=1)


def buscar_dolar(inicio: date, fim: date) -> pd.DataFrame:
    """Busca a cotação do dólar entre duas datas, como texto, do jeito que a API entrega."""
    registros = []
    for ini, fi in janelas(inicio, fim):
        params = {
            "formato": "json",
            "dataInicial": ini.strftime("%d/%m/%Y"),
            "dataFinal": fi.strftime("%d/%m/%Y"),
        }
        dados = _get_json(URL.format(serie=SERIE_DOLAR_VENDA), params)
        log.info("BCB %s a %s: %d registros", params["dataInicial"], params["dataFinal"], len(dados))
        registros.extend(dados)
    return pd.DataFrame(registros, columns=["data", "valor"], dtype=str)
"""Conector do Open-Meteo: chuva diária por cidade (API de histórico, ERA5).

Dados do Open-Meteo.com, licença CC BY 4.0 (citar a fonte no README e no site).
"""

import logging
import time
from datetime import date

import pandas as pd
import requests

log = logging.getLogger(__name__)

URL = "https://archive-api.open-meteo.com/v1/archive"
TIMEOUT_SEGUNDOS = 30
MAX_TENTATIVAS = 4
PAUSA_ENTRE_CIDADES = 0.5  # o limite gratuito é de 600 chamadas por minuto

COLUNAS = ["cidade", "uf", "latitude", "longitude", "data", "precipitacao_mm"]


def _get_json(url: str, params: dict):
    """GET com timeout e novas tentativas com espera crescente (2s, 4s, 8s)."""
    for tentativa in range(1, MAX_TENTATIVAS + 1):
        try:
            resposta = requests.get(url, params=params, timeout=TIMEOUT_SEGUNDOS)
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


def buscar_chuva_cidade(cidade, uf, latitude, longitude, inicio: date, fim: date) -> pd.DataFrame:
    """Chuva diária (mm) de uma cidade, como texto, do jeito que a API entrega."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": inicio.isoformat(),
        "end_date": fim.isoformat(),
        "daily": "precipitation_sum",
        # "auto" usa o fuso da própria coordenada: o dia fecha na hora local
        "timezone": "auto",
    }
    dados = _get_json(URL, params)

    diario = dados.get("daily") if isinstance(dados, dict) else None
    if not diario or "time" not in diario or "precipitation_sum" not in diario:
        raise ValueError(f"Resposta inesperada do Open-Meteo para {cidade}: {str(dados)[:200]}")

    df = pd.DataFrame(
        {"data": diario["time"], "precipitacao_mm": diario["precipitation_sum"]}
    ).astype("string")
    df["cidade"] = cidade
    df["uf"] = uf
    df["latitude"] = str(latitude)
    df["longitude"] = str(longitude)
    return df[COLUNAS]


def buscar_chuva(cidades: pd.DataFrame, inicio: date, fim: date) -> pd.DataFrame:
    """Busca a chuva de todas as cidades (colunas cidade, uf, latitude, longitude)."""
    partes = []
    for cidade in cidades.itertuples(index=False):
        df = buscar_chuva_cidade(
            cidade.cidade, cidade.uf, cidade.latitude, cidade.longitude, inicio, fim
        )
        log.info("Open-Meteo %s/%s: %d dias", cidade.cidade, cidade.uf, len(df))
        partes.append(df)
        time.sleep(PAUSA_ENTRE_CIDADES)
    return pd.concat(partes, ignore_index=True)

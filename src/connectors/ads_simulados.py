"""Gerador de dados de anúncios simulados (Google Ads e Meta Ads).

Os números são inventados, mas seguem o volume diário de pedidos da Olist:
dias com mais pedidos (como a Black Friday) têm mais cliques e conversões.
Com a mesma semente e os mesmos pedidos, o resultado é sempre idêntico.

As colunas lembram as das APIs de cada plataforma (nomes simplificados) e
saem como texto, para entrar na camada bruta sem alteração.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

SEMENTE_PADRAO = 42


@dataclass(frozen=True)
class Campanha:
    plataforma: str  # "google" ou "meta"
    id: str
    nome: str
    peso: float  # conversões esperadas por pedido da loja
    ctr: float  # cliques / impressões
    cvr: float  # conversões / cliques
    cpc: float  # custo médio por clique, em R$


# O peso total é 0,55: cerca de 55% dos pedidos vêm de mídia paga.
# Ticket médio de ~R$ 140: ROAS = 140 * cvr / cpc.
CAMPANHAS = [
    Campanha("google", "g01", "Pesquisa | Marca", 0.10, 0.120, 0.060, 0.90),
    Campanha("google", "g02", "Pesquisa | Genérico", 0.06, 0.035, 0.022, 1.60),
    Campanha("google", "g03", "Shopping | Catálogo", 0.12, 0.012, 0.028, 0.70),
    Campanha("google", "g04", "Display | Remarketing", 0.05, 0.006, 0.018, 0.45),
    Campanha("meta", "m01", "Prospecção | Interesses", 0.05, 0.011, 0.009, 0.80),
    Campanha("meta", "m02", "Remarketing | Carrinho", 0.08, 0.022, 0.032, 0.65),
    Campanha("meta", "m03", "Catálogo | Dinâmico", 0.06, 0.016, 0.020, 0.75),
    Campanha("meta", "m04", "Vídeo | Reconhecimento", 0.03, 0.0035, 0.003, 0.90),
]


def _simular(camp: Campanha, base: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    n = len(base)
    pedidos = base["pedidos"].to_numpy(dtype=float)
    ticket = base["ticket_medio"].to_numpy(dtype=float)

    # Cada etapa do funil sai da anterior: conversões <= cliques <= impressões.
    impressoes_esperadas = pedidos * camp.peso / camp.cvr / camp.ctr
    impressoes = rng.poisson(impressoes_esperadas)
    cliques = rng.binomial(impressoes, camp.ctr)
    conversoes = rng.binomial(cliques, camp.cvr)
    custo = cliques * camp.cpc * rng.lognormal(0, 0.08, n)
    valor = conversoes * ticket * rng.lognormal(0, 0.10, n)

    return pd.DataFrame(
        {
            "data": base["data"].to_numpy(),
            "campanha_id": camp.id,
            "campanha": camp.nome,
            "impressoes": impressoes,
            "cliques": cliques,
            "custo": np.round(custo, 2),
            "conversoes": conversoes,
            "valor_conversoes": np.round(valor, 2),
        }
    )


def gerar(pedidos_dia: pd.DataFrame, semente: int = SEMENTE_PADRAO) -> dict[str, pd.DataFrame]:
    """Gera as tabelas ads_google e ads_meta.

    pedidos_dia: colunas data (AAAA-MM-DD), pedidos e ticket_medio (R$).
    """
    base = pedidos_dia.sort_values("data").reset_index(drop=True)
    rng = np.random.default_rng(semente)
    partes = {"google": [], "meta": []}
    for camp in CAMPANHAS:
        partes[camp.plataforma].append(_simular(camp, base, rng))

    google = pd.concat(partes["google"], ignore_index=True)
    meta = pd.concat(partes["meta"], ignore_index=True)

    # Formato próprio de cada plataforma. O Google informa o custo em
    # micro-unidades (1 real = 1.000.000); a Meta, em reais.
    ads_google = pd.DataFrame(
        {
            "segments_date": google["data"],
            "campaign_id": google["campanha_id"],
            "campaign_name": google["campanha"],
            "metrics_impressions": google["impressoes"],
            "metrics_clicks": google["cliques"],
            "metrics_cost_micros": (google["custo"] * 1_000_000).round().astype("int64"),
            "metrics_conversions": google["conversoes"],
            "metrics_conversions_value": google["valor_conversoes"],
        }
    )
    ads_meta = pd.DataFrame(
        {
            "date_start": meta["data"],
            "campaign_id": meta["campanha_id"],
            "campaign_name": meta["campanha"],
            "impressions": meta["impressoes"],
            "clicks": meta["cliques"],
            "spend": meta["custo"],
            "purchases": meta["conversoes"],
            "purchase_value": meta["valor_conversoes"],
        }
    )
    # A camada bruta guarda tudo como texto.
    return {
        "ads_google": ads_google.astype("string"),
        "ads_meta": ads_meta.astype("string"),
    }

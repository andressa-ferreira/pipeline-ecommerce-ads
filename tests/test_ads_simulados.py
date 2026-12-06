import pandas as pd
import pytest

from src.connectors import ads_simulados as ads


def pedidos_exemplo(dias=60):
    datas = pd.date_range("2017-01-01", periods=dias).strftime("%Y-%m-%d")
    pedidos = [100 + 10 * (i % 7) for i in range(dias)]
    return pd.DataFrame({"data": datas, "pedidos": pedidos, "ticket_medio": 140.0})


def test_mesma_semente_gera_os_mesmos_dados():
    a = ads.gerar(pedidos_exemplo(), semente=1)
    b = ads.gerar(pedidos_exemplo(), semente=1)
    for nome in a:
        pd.testing.assert_frame_equal(a[nome], b[nome])


def test_semente_diferente_muda_os_dados():
    a = ads.gerar(pedidos_exemplo(), semente=1)
    b = ads.gerar(pedidos_exemplo(), semente=2)
    assert not a["ads_google"].equals(b["ads_google"])


def test_colunas_de_cada_plataforma():
    t = ads.gerar(pedidos_exemplo())
    assert "metrics_cost_micros" in t["ads_google"].columns
    assert "spend" in t["ads_meta"].columns
    assert len(t["ads_google"]) == 4 * 60
    assert len(t["ads_meta"]) == 4 * 60


@pytest.mark.parametrize("nome,imp,cli,conv", [
    ("ads_google", "metrics_impressions", "metrics_clicks", "metrics_conversions"),
    ("ads_meta", "impressions", "clicks", "purchases"),
])
def test_funil_faz_sentido(nome, imp, cli, conv):
    df = ads.gerar(pedidos_exemplo())[nome]
    imp, cli, conv = (df[c].astype(int) for c in (imp, cli, conv))
    assert (cli <= imp).all()
    assert (conv <= cli).all()


def test_dia_sem_pedidos_nao_tem_gasto():
    base = pedidos_exemplo(10)
    base.loc[3, "pedidos"] = 0
    g = ads.gerar(base)["ads_google"]
    dia = g[g["segments_date"] == base.loc[3, "data"]]
    assert (dia["metrics_cost_micros"].astype(int) == 0).all()


def test_tudo_sai_como_texto():
    for df in ads.gerar(pedidos_exemplo()).values():
        assert all(str(t) == "string" for t in df.dtypes)
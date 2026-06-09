"""Testes da camada de providers (rodam sem a interface Streamlit)."""

from src.config import classificar_iqar
from src.providers import get_focos, get_meteorologia, get_qualidade_ar, get_seca

COLUNAS_FOCOS = {"data_hora", "satelite", "estado", "uf", "municipio", "bioma",
                 "dias_sem_chuva", "precipitacao", "risco_fogo", "latitude",
                 "longitude", "frp", "data"}


def test_focos_schema_e_volume():
    df = get_focos(total_focos=2000)
    assert COLUNAS_FOCOS.issubset(df.columns)
    assert len(df) == 2000
    assert df["risco_fogo"].between(0, 1).all()
    assert df["latitude"].between(-35, 7).all()
    assert df["longitude"].between(-75, -32).all()


def test_focos_deterministico():
    a = get_focos(total_focos=1500, seed=7)
    b = get_focos(total_focos=1500, seed=7)
    assert a.equals(b)  # mesma seed -> mesmo resultado (reprodutibilidade)


def test_seca_categorias_validas():
    df = get_seca()
    atual = df[df["data"] == df["data"].max()]
    assert set(df["categoria"].unique()).issubset({"", "S0", "S1", "S2", "S3", "S4"})
    # 8 UFs reais com 100% do territorio em seca (nov/2025).
    cem_pct = set(atual[atual["pct_territorio"] >= 99]["uf"])
    assert {"CE", "DF", "GO", "MG", "PI", "RJ", "SP", "TO"}.issubset(cem_pct)


def test_qualidade_ar_classificacao():
    df = get_qualidade_ar()
    assert df["iqar"].between(0, 400).all()
    # a categoria precisa ser coerente com a faixa do indice.
    for _, r in df.iterrows():
        assert r["categoria"] == classificar_iqar(r["iqar"]).nome


def test_meteorologia_uma_linha_por_uf():
    df = get_meteorologia()
    assert df["uf"].is_unique
    assert df["umidade"].between(0, 100).all()
    assert (df["dias_sem_chuva"] >= 0).all()

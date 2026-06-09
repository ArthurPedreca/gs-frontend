"""Testes da pipeline de focos (filtros e agregacoes)."""

from src.providers import get_focos
from src.pipelines.fire_pipeline import (
    FiltrosFogo,
    agregar_por_bioma,
    agregar_por_estado,
    aplicar_filtros,
    kpis,
    serie_diaria,
    top_municipios,
)

DF = get_focos(total_focos=3000, seed=1)


def test_filtro_por_uf():
    out = aplicar_filtros(DF, FiltrosFogo(ufs=["MT"]))
    assert not out.empty
    assert set(out["uf"].unique()) == {"MT"}


def test_filtro_risco_minimo():
    out = aplicar_filtros(DF, FiltrosFogo(risco_min=0.8))
    assert (out["risco_fogo"] >= 0.8).all()
    assert len(out) <= len(DF)


def test_filtro_combinado_bioma_e_risco():
    out = aplicar_filtros(DF, FiltrosFogo(biomas=["Cerrado"], risco_min=0.5))
    assert set(out["bioma"].unique()).issubset({"Cerrado"})
    assert (out["risco_fogo"] >= 0.5).all()


def test_agregar_por_estado_preserva_total():
    agg = agregar_por_estado(DF)
    assert agg["focos"].sum() == len(DF)
    assert agg["focos"].is_monotonic_decreasing  # ordenado do maior p/ menor


def test_serie_diaria_estrutura():
    serie = serie_diaria(DF)
    assert {"data", "focos", "risco_medio", "frp_medio"}.issubset(serie.columns)
    assert serie["focos"].sum() == len(DF)


def test_top_municipios_limite():
    top = top_municipios(DF, n=5)
    assert len(top) <= 5
    assert top["focos"].is_monotonic_decreasing


def test_kpis_chaves():
    k = kpis(DF)
    assert {"focos", "criticos", "risco_medio", "frp_max",
            "uf_critica", "bioma_critico"}.issubset(k)
    assert k["focos"] == len(DF)


def test_pipeline_lida_com_vazio():
    vazio = aplicar_filtros(DF, FiltrosFogo(ufs=["XX"]))  # UF inexistente
    assert vazio.empty
    assert kpis(vazio)["focos"] == 0
    assert serie_diaria(vazio).empty
    assert agregar_por_bioma(vazio).empty

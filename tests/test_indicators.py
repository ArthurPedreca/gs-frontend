"""Testes dos indicadores nacionais e da geracao de alertas."""

from src.providers import get_focos, get_meteorologia, get_qualidade_ar, get_seca
from src.pipelines.fire_pipeline import agregar_por_estado, serie_diaria
from src.pipelines.indicators_pipeline import (
    gerar_alertas,
    indicadores_nacionais,
)
from src.pipelines.risk_pipeline import (
    detectar_anomalias,
    prever_risco_estados,
    treinar_modelo_risco,
)

FOCOS = get_focos(total_focos=4000, seed=4)
SECA = get_seca()
AR = get_qualidade_ar()
METEO = get_meteorologia()
FOGO_UF = agregar_por_estado(FOCOS)
RISCO = prever_risco_estados(treinar_modelo_risco(n=2500, seed=4), METEO, FOGO_UF)
ANOM = detectar_anomalias(serie_diaria(FOCOS))


def test_indicadores_nacionais_chaves():
    ind = indicadores_nacionais(FOCOS, SECA, AR, RISCO)
    esperadas = {"focos_total", "focos_criticos", "ufs_seca_extrema",
                 "ufs_seca_total", "cidades_ar_ruim", "uf_maior_risco",
                 "prob_maior_risco"}
    assert esperadas.issubset(ind)
    assert ind["focos_total"] == len(FOCOS)
    assert ind["ufs_seca_total"] >= 8  # 8 UFs com 100% (nov/2025)


def test_gerar_alertas_estrutura():
    alertas = gerar_alertas(FOGO_UF, RISCO, AR, SECA, ANOM)
    assert len(alertas) > 0
    chaves = {"id", "tipo", "severidade", "titulo", "local",
              "descricao", "recomendacao", "fonte", "score"}
    for a in alertas:
        assert chaves.issubset(a)
        assert a["severidade"] in [
            "Seguro", "Atencao", "Alerta", "Critico", "Emergencia"]


def test_alertas_ordenados_por_severidade():
    alertas = gerar_alertas(FOGO_UF, RISCO, AR, SECA, ANOM)
    ordem = {"Emergencia": 0, "Critico": 1, "Alerta": 2, "Atencao": 3, "Seguro": 4}
    severidades = [ordem[a["severidade"]] for a in alertas]
    assert severidades == sorted(severidades)  # mais grave primeiro


def test_alertas_tem_tipos_variados():
    tipos = {a["tipo"] for a in gerar_alertas(FOGO_UF, RISCO, AR, SECA, ANOM)}
    # deve cruzar mais de uma fonte (fogo, ar, seca, modelo...).
    assert len(tipos) >= 2

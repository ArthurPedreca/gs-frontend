"""Testes do modelo de IA e da deteccao de anomalias."""

import pandas as pd

from src.providers import get_focos, get_meteorologia
from src.pipelines.fire_pipeline import agregar_por_estado, serie_diaria
from src.pipelines.risk_pipeline import (
    classificar_nivel,
    detectar_anomalias,
    prever_risco_estados,
    treinar_modelo_risco,
)

BUNDLE = treinar_modelo_risco(n=3000, seed=3)


def test_modelo_tem_boa_qualidade():
    # O sinal e aprendivel: modelo deve superar bem o acaso.
    assert BUNDLE.acuracia >= 0.75
    assert BUNDLE.auc >= 0.80
    assert BUNDLE.n_treino > 0


def test_importancias_somam_um():
    soma = sum(BUNDLE.importancias.values())
    assert abs(soma - 1.0) < 0.02
    # variaveis de estiagem/umidade devem ter peso relevante.
    assert BUNDLE.importancias["dias_sem_chuva"] > 0


def test_classificar_nivel_limites():
    assert classificar_nivel(0.10) == "Seguro"
    assert classificar_nivel(0.50) == "Atencao"
    assert classificar_nivel(0.70) == "Alerta"
    assert classificar_nivel(0.80) == "Critico"
    assert classificar_nivel(0.95) == "Emergencia"


def test_prever_risco_estados():
    focos = get_focos(total_focos=2000, seed=2)
    risco = prever_risco_estados(BUNDLE, get_meteorologia(), agregar_por_estado(focos))
    assert risco["prob_incendio"].between(0, 1).all()
    assert risco["nivel"].isin(
        ["Seguro", "Atencao", "Alerta", "Critico", "Emergencia"]).all()
    assert risco["uf"].is_unique


def test_detectar_anomalias_marca_pico():
    # Serie sintetica com um pico evidente deve ser sinalizada.
    base = [10] * 25 + [90] + [10] * 4
    serie = pd.DataFrame({
        "data": pd.date_range("2025-01-01", periods=len(base)),
        "focos": base,
    })
    out = detectar_anomalias(serie)
    assert "anomalia" in out.columns
    assert bool(out["anomalia"].any())


def test_detectar_anomalias_serie_real():
    serie = serie_diaria(get_focos(total_focos=4000, seed=5))
    out = detectar_anomalias(serie)
    assert len(out) == len(serie)
    assert {"zscore", "anomalia"}.issubset(out.columns)

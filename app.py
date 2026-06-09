"""BRASA - Central de Eventos Climaticos Extremos (ponto de entrada).

Este arquivo e propositalmente FINO: ele apenas orquestra as camadas. Toda a
logica vive em ``src/`` (providers, pipelines, features, state, ui). Aqui
acontece a composicao do layout, o ciclo de carregamento com design para
latencia e o roteamento entre as abas.

Execucao:
    streamlit run app.py
"""

from __future__ import annotations

import time

import streamlit as st

from src.config import APP_NAME
from src.pipelines.fire_pipeline import (
    aplicar_filtros,
    agregar_por_estado,
    serie_diaria,
)
from src.pipelines.risk_pipeline import detectar_anomalias, prever_risco_estados
from src.state.data_access import (
    carregar_ar,
    carregar_focos,
    carregar_meteo,
    carregar_modelo,
    carregar_seca,
)
from src.state.session import KEYS, inicializar_estado
from src.ui.components import rodape
from src.ui.sidebar import render_sidebar
from src.ui.theme import configurar_pagina, injetar_css, render_marca
from src.features import alerts, analytics, fire_monitor, overview, risk_ai


def _bootstrap() -> dict:
    """Carrega dados e modelo com tratamento visual de latencia.

    Na 1a carga da sessao mostra um painel de progresso (design para latencia).
    Nos reruns seguintes os dados ja estao em cache e retornam instantaneamente.
    """
    if not st.session_state[KEYS["carregado"]]:
        with st.status("Conectando aos satelites e fontes oficiais...",
                       expanded=True) as status:
            st.write("📡 Baixando focos de calor (BDQueimadas / INPE)...")
            focos = carregar_focos(); time.sleep(0.5)
            st.write("💧 Consultando o Monitor de Secas (ANA)...")
            seca = carregar_seca(); time.sleep(0.3)
            st.write("🌫️ Lendo estacoes de qualidade do ar (IQAr)...")
            ar = carregar_ar(); time.sleep(0.3)
            st.write("🌡️ Agregando meteorologia por UF...")
            meteo = carregar_meteo(); time.sleep(0.2)
            st.write("🤖 Treinando modelo de risco de incendio...")
            modelo = carregar_modelo(); time.sleep(0.4)
            status.update(label="Dados sincronizados e modelo pronto ✅",
                          state="complete", expanded=False)
        st.session_state[KEYS["carregado"]] = True
    else:
        focos, seca, ar = carregar_focos(), carregar_seca(), carregar_ar()
        meteo, modelo = carregar_meteo(), carregar_modelo()

    return {"focos": focos, "seca": seca, "ar": ar, "meteo": meteo, "modelo": modelo}


def _montar_contexto(dados: dict, filtros) -> dict:
    """Aplica filtros e calcula os derivados compartilhados pelas telas."""
    focos_filtrados = aplicar_filtros(dados["focos"], filtros)
    fogo_uf = agregar_por_estado(focos_filtrados)

    meteo = dados["meteo"]
    if filtros.ufs:
        meteo = meteo[meteo["uf"].isin(filtros.ufs)]

    risco = prever_risco_estados(dados["modelo"], meteo, fogo_uf)
    serie = detectar_anomalias(serie_diaria(focos_filtrados))

    return {
        **dados,
        "focos_filtrados": focos_filtrados,
        "fogo_uf": fogo_uf,
        "risco": risco,
        "serie": serie,
    }


def main() -> None:
    configurar_pagina()
    injetar_css()
    inicializar_estado()
    render_marca()

    dados = _bootstrap()
    filtros = render_sidebar()
    ctx = _montar_contexto(dados, filtros)

    aba_panorama, aba_mapa, aba_analises, aba_risco, aba_alertas = st.tabs([
        "🧭 Panorama", "🗺️ Queimadas", "📊 Analises",
        "🤖 Risco IA", "🚨 Sala de Alertas",
    ])
    with aba_panorama:
        overview.render(ctx)
    with aba_mapa:
        fire_monitor.render(ctx)
    with aba_analises:
        analytics.render(ctx)
    with aba_risco:
        risk_ai.render(ctx)
    with aba_alertas:
        alerts.render(ctx)

    rodape("Dados simulados com base em estatisticas reais de 2025.")


if __name__ == "__main__":
    main()

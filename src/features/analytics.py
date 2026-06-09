"""Tendencias e comparativos."""

from __future__ import annotations

import streamlit as st

from src.config import PALETA
from src.pipelines.fire_pipeline import (
    agregar_por_bioma,
    agregar_por_estado,
    matriz_bioma_semana,
    serie_diaria,
)
from src.ui import charts
from src.ui.components import cabecalho_secao, legenda_criticidade


def render(ctx: dict) -> None:
    df = ctx["focos_filtrados"]
    cabecalho_secao(
        "Analises & Tendencias",
        "Evolucao do risco no tempo, no territorio e entre biomas.",
    )

    aba_tempo, aba_territorio, aba_sazonal = st.tabs(
        ["📈 Tendencia", "🗺️ Territorio", "🔥 Sazonalidade"])

    with aba_tempo:
        col1, col2 = st.columns(2)
        serie = serie_diaria(df)
        with col1:
            st.markdown("##### Risco medio diario")
            st.plotly_chart(
                charts.serie_temporal(serie, y="risco_medio", cor=PALETA.alerta),
                width="stretch")
        with col2:
            st.markdown("##### FRP medio diario")
            st.plotly_chart(
                charts.serie_temporal(serie, y="frp_medio", cor=PALETA.critico),
                width="stretch")

    with aba_territorio:
        legenda_criticidade("Risco medio")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("##### Focos por UF")
            st.plotly_chart(
                charts.barras_ranking(agregar_por_estado(df).head(14),
                                      x="focos", y="uf", cor_valor="risco_medio"),
                width="stretch")
        with col2:
            st.markdown("##### Risco medio por bioma")
            st.plotly_chart(
                charts.barras_ranking(agregar_por_bioma(df),
                                      x="risco_medio", y="bioma", cor_valor="risco_medio"),
                width="stretch")

    with aba_sazonal:
        st.markdown("##### Intensidade de focos por bioma x semana")
        st.pyplot(charts.heatmap_bioma_semana(matriz_bioma_semana(df)),
                  width="stretch")

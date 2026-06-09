"""Risco de incendio previsto pelo modelo."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.ui import charts
from src.ui.components import (
    badge,
    cabecalho_secao,
    legenda_criticidade,
    linha_kpis,
)


def render(ctx: dict) -> None:
    bundle = ctx["modelo"]
    risco = ctx["risco"]

    cabecalho_secao(
        "Risco Preditivo de Incendio",
        "Modelo Gradient Boosting que estima a probabilidade de risco alto por UF.",
    )

    linha_kpis([
        {"label": "Acuracia (teste)", "valor": f"{bundle.acuracia*100:.1f}%",
         "ajuda": "Acertos na base de validacao", "nivel": "Seguro"},
        {"label": "ROC AUC", "valor": f"{bundle.auc:.3f}",
         "ajuda": "Poder de separacao", "nivel": "Seguro"},
        {"label": "Amostras de treino", "valor": f"{bundle.n_treino:,}".replace(",", "."),
         "ajuda": "Exemplos de treino"},
        {"label": "Variaveis", "valor": str(len(bundle.importancias)),
         "ajuda": "Features preditoras"},
    ])

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("##### O que mais pesa no risco")
        imp = (pd.DataFrame({"variavel": list(bundle.importancias.keys()),
                             "importancia": list(bundle.importancias.values())})
               .sort_values("importancia"))
        st.plotly_chart(
            charts.barras_ranking(imp, x="importancia", y="variavel"),
            width="stretch")

    with col2:
        st.markdown("##### Inspecionar uma UF")
        opcoes = risco["estado"].tolist()
        escolha = st.selectbox("Estado", opcoes, index=0, key="risco_uf_sel")
        linha = risco[risco["estado"] == escolha].iloc[0]
        st.plotly_chart(
            charts.gauge_risco(linha["prob_incendio"],
                               titulo=f"Risco previsto - {escolha}"),
            width="stretch")
        st.markdown(
            badge(linha["nivel"], linha["nivel"]) +
            f"&nbsp; Umidade {linha['umidade']:.0f}% · "
            f"{int(linha['dias_sem_chuva'])} dias sem chuva · "
            f"vento {linha['vento_kmh']:.0f} km/h",
            unsafe_allow_html=True)

    st.divider()
    st.markdown("##### Ranking de risco previsto por UF")
    legenda_criticidade()
    st.plotly_chart(
        charts.barras_ranking(risco.head(15), x="prob_incendio", y="uf",
                              cor_valor="prob_incendio"),
        width="stretch")

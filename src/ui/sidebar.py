"""Sidebar com os filtros do dashboard."""

from __future__ import annotations

import datetime as dt

import streamlit as st

from src.config import (
    APP_NAME,
    BIOMAS,
    DEFAULT_WINDOW_DAYS,
    SATELITES,
    SIGLAS,
)
from src.pipelines.fire_pipeline import FiltrosFogo
from src.state.session import KEYS, ler_filtros


def _resetar_filtros() -> None:
    hoje = dt.date.today()
    st.session_state[KEYS["datas"]] = (hoje - dt.timedelta(days=DEFAULT_WINDOW_DAYS), hoje)
    st.session_state[KEYS["ufs"]] = []
    st.session_state[KEYS["biomas"]] = []
    st.session_state[KEYS["satelites"]] = []
    st.session_state[KEYS["risco_min"]] = 0.0


def render_sidebar() -> FiltrosFogo:
    with st.sidebar:
        st.markdown(f"### 🔥 {APP_NAME}")
        st.caption("Monitoramento de eventos climaticos extremos")
        st.divider()

        st.markdown("#### 🎛️ Filtros")

        hoje = dt.date.today()
        st.date_input(
            "Periodo de analise",
            key=KEYS["datas"],
            min_value=hoje - dt.timedelta(days=DEFAULT_WINDOW_DAYS + 5),
            max_value=hoje,
            format="DD/MM/YYYY",
        )

        st.multiselect(
            "Unidades federativas (UF)", options=SIGLAS, key=KEYS["ufs"],
            placeholder="Todas as UFs")

        st.multiselect(
            "Biomas", options=BIOMAS, key=KEYS["biomas"],
            placeholder="Todos os biomas")

        st.multiselect(
            "Satelite", options=SATELITES, key=KEYS["satelites"],
            placeholder="Todos os satelites")

        st.slider(
            "Risco de fogo minimo", min_value=0.0, max_value=1.0, step=0.05,
            key=KEYS["risco_min"])

        st.button("🧹 Limpar filtros", width="stretch",
                  on_click=_resetar_filtros)

        st.divider()
        filtros = ler_filtros()
        _resumo_ativo(filtros)

        st.caption("Fontes: INPE/BDQueimadas · Monitor de Secas/ANA · "
                   "IQAr/CONAMA 506-2024")
    return filtros


def _resumo_ativo(f: FiltrosFogo) -> None:
    ativos = []
    if f.ufs:
        ativos.append(f"UF: {', '.join(f.ufs)}")
    if f.biomas:
        ativos.append(f"Bioma: {', '.join(f.biomas)}")
    if f.satelites:
        ativos.append(f"Satelite: {len(f.satelites)} selec.")
    if f.risco_min > 0:
        ativos.append(f"Risco >= {f.risco_min:.2f}")
    if ativos:
        st.markdown("**Filtros ativos**")
        for a in ativos:
            st.caption(f"• {a}")
    else:
        st.caption("Nenhum filtro ativo - visao nacional completa.")

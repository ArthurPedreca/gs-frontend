"""Sidebar de filtros - componente reutilizavel e reativo.

Renderiza os filtros interativos que controlam TODAS as telas. Os widgets usam
``key`` ligado ao ``session_state`` (camada ``state``), de modo que a selecao do
usuario sobrevive ao ciclo de rerun do Streamlit. Expoe ``render_sidebar`` que
devolve os filtros ja tipados (``FiltrosFogo``).
"""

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
    """Callback do botao 'Limpar' - executa antes dos widgets do proximo rerun."""
    hoje = dt.date.today()
    st.session_state[KEYS["datas"]] = (hoje - dt.timedelta(days=DEFAULT_WINDOW_DAYS), hoje)
    st.session_state[KEYS["ufs"]] = []
    st.session_state[KEYS["biomas"]] = []
    st.session_state[KEYS["satelites"]] = []
    st.session_state[KEYS["risco_min"]] = 0.0


def render_sidebar() -> FiltrosFogo:
    """Desenha a sidebar de filtros e retorna o estado atual dos filtros."""
    with st.sidebar:
        st.markdown(f"### 🔥 {APP_NAME}")
        st.caption("Central de monitoramento de eventos climaticos extremos")
        st.divider()

        st.markdown("#### 🎛️ Filtros")

        hoje = dt.date.today()
        st.date_input(
            "Periodo de analise",
            key=KEYS["datas"],
            min_value=hoje - dt.timedelta(days=DEFAULT_WINDOW_DAYS + 5),
            max_value=hoje,
            format="DD/MM/YYYY",
            help="Intervalo de datas dos focos exibidos.",
        )

        st.multiselect(
            "Unidades federativas (UF)", options=SIGLAS, key=KEYS["ufs"],
            placeholder="Todas as UFs",
            help="Vazio = Brasil inteiro.")

        st.multiselect(
            "Biomas", options=BIOMAS, key=KEYS["biomas"],
            placeholder="Todos os biomas")

        st.multiselect(
            "Satelite", options=SATELITES, key=KEYS["satelites"],
            placeholder="Todos os satelites",
            help="Satelite de deteccao (referencia INPE: AQUA_M-T).")

        st.slider(
            "Risco de fogo minimo", min_value=0.0, max_value=1.0, step=0.05,
            key=KEYS["risco_min"],
            help="Mostra apenas focos com RiscoFogo >= valor selecionado.")

        st.button("🧹 Limpar filtros", width="stretch",
                  on_click=_resetar_filtros)

        st.divider()
        filtros = ler_filtros()
        _resumo_ativo(filtros)

        st.caption("Fontes: INPE/BDQueimadas · Monitor de Secas/ANA · "
                   "IQAr/CONAMA 506-2024")
    return filtros


def _resumo_ativo(f: FiltrosFogo) -> None:
    """Mostra um resumo dos filtros ativos (feedback ao usuario)."""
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

"""Acesso a dados com cache - fronteira entre providers/pipelines e a UI.

Aqui ficam as funcoes decoradas com ``@st.cache_data`` (dados) e
``@st.cache_resource`` (modelo de IA). Esse e o ponto que demonstra o dominio do
ciclo de rerun do Streamlit: chamadas custosas (geracao dos focos, treino do
modelo) rodam UMA vez e sao reaproveitadas a cada rerun, em vez de reexecutarem
a cada interacao de filtro.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.pipelines.risk_pipeline import ModeloRisco, treinar_modelo_risco
from src.providers import (
    get_focos,
    get_meteorologia,
    get_qualidade_ar,
    get_seca,
)


@st.cache_data(show_spinner=False)
def carregar_focos() -> pd.DataFrame:
    """Focos de calor (BDQueimadas/INPE) - cacheado entre reruns."""
    return get_focos()


@st.cache_data(show_spinner=False)
def carregar_seca() -> pd.DataFrame:
    """Panorama de seca (Monitor de Secas/ANA) - cacheado."""
    return get_seca()


@st.cache_data(show_spinner=False)
def carregar_ar() -> pd.DataFrame:
    """Qualidade do ar por estacao (IQAr) - cacheado."""
    return get_qualidade_ar()


@st.cache_data(show_spinner=False)
def carregar_meteo() -> pd.DataFrame:
    """Meteorologia por UF - cacheado."""
    return get_meteorologia()


@st.cache_resource(show_spinner=False)
def carregar_modelo() -> ModeloRisco:
    """Modelo de risco de incendio - treinado UMA vez (cache_resource)."""
    return treinar_modelo_risco()

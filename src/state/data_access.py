"""Carregamento dos dados e do modelo, com cache do Streamlit."""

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
    return get_focos()


@st.cache_data(show_spinner=False)
def carregar_seca() -> pd.DataFrame:
    return get_seca()


@st.cache_data(show_spinner=False)
def carregar_ar() -> pd.DataFrame:
    return get_qualidade_ar()


@st.cache_data(show_spinner=False)
def carregar_meteo() -> pd.DataFrame:
    return get_meteorologia()


@st.cache_resource(show_spinner=False)
def carregar_modelo() -> ModeloRisco:
    return treinar_modelo_risco()

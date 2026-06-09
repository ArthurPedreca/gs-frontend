"""Estado da sessao: filtros e decisoes da Sala de Alertas."""

from __future__ import annotations

import datetime as dt

import streamlit as st

from src.config import DEFAULT_WINDOW_DAYS
from src.pipelines.fire_pipeline import FiltrosFogo

KEYS = {
    "datas": "flt_datas",
    "ufs": "flt_ufs",
    "biomas": "flt_biomas",
    "satelites": "flt_satelites",
    "risco_min": "flt_risco_min",
    "decisoes": "decisoes_alertas",
    "carregado": "dados_carregados",
}


def inicializar_estado() -> None:
    hoje = dt.date.today()
    defaults = {
        KEYS["datas"]: (hoje - dt.timedelta(days=DEFAULT_WINDOW_DAYS), hoje),
        KEYS["ufs"]: [],
        KEYS["biomas"]: [],
        KEYS["satelites"]: [],
        KEYS["risco_min"]: 0.0,
        KEYS["decisoes"]: {},
        KEYS["carregado"]: False,
    }
    for chave, valor in defaults.items():
        if chave not in st.session_state:
            st.session_state[chave] = valor


def ler_filtros() -> FiltrosFogo:
    datas = st.session_state.get(KEYS["datas"])
    if isinstance(datas, (tuple, list)) and len(datas) == 2:
        data_inicio, data_fim = datas
    else:
        data_inicio = data_fim = None
    return FiltrosFogo(
        data_inicio=data_inicio,
        data_fim=data_fim,
        ufs=list(st.session_state.get(KEYS["ufs"], [])),
        biomas=list(st.session_state.get(KEYS["biomas"], [])),
        satelites=list(st.session_state.get(KEYS["satelites"], [])),
        risco_min=float(st.session_state.get(KEYS["risco_min"], 0.0)),
    )


def registrar_decisao(alerta_id: str, decisao: str, justificativa: str = "",
                      severidade_final: str | None = None) -> None:
    st.session_state[KEYS["decisoes"]][alerta_id] = {
        "decisao": decisao,
        "justificativa": justificativa,
        "severidade_final": severidade_final,
        "quando": dt.datetime.now().strftime("%d/%m %H:%M"),
    }


def get_decisao(alerta_id: str) -> dict | None:
    return st.session_state.get(KEYS["decisoes"], {}).get(alerta_id)


def resumo_decisoes() -> dict:
    decisoes = st.session_state.get(KEYS["decisoes"], {})
    contagem = {"Aprovado": 0, "Ajustado": 0, "Recusado": 0, "Pendente": 0}
    for d in decisoes.values():
        contagem[d["decisao"]] = contagem.get(d["decisao"], 0) + 1
    return contagem

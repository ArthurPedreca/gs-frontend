"""Gerenciamento centralizado de estado via ``st.session_state``.

Toda leitura/escrita de estado persistente da aplicacao passa por aqui. Isso
mantem as ``features`` desacopladas dos detalhes do ``session_state`` e garante
que o ciclo de rerun do Streamlit preserve:

- os filtros selecionados na sidebar;
- as decisoes humanas tomadas na Sala de Alertas (human-in-the-loop);
- a flag de "dados carregados" (usada no design para latencia).
"""

from __future__ import annotations

import datetime as dt

import streamlit as st

from src.config import DEFAULT_WINDOW_DAYS
from src.pipelines.fire_pipeline import FiltrosFogo

# Nomes canonicos das chaves de estado (evita strings soltas pelo codigo).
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
    """Define os valores padrao no primeiro carregamento da sessao."""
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
    """Le os filtros atuais do ``session_state`` como objeto de dominio."""
    datas = st.session_state.get(KEYS["datas"])
    if isinstance(datas, (tuple, list)) and len(datas) == 2:
        data_inicio, data_fim = datas
    else:  # usuario ainda selecionando o intervalo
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
    """Persiste a decisao humana sobre um alerta sugerido pelo sistema."""
    st.session_state[KEYS["decisoes"]][alerta_id] = {
        "decisao": decisao,  # "Aprovado", "Ajustado", "Recusado"
        "justificativa": justificativa,
        "severidade_final": severidade_final,
        "quando": dt.datetime.now().strftime("%d/%m %H:%M"),
    }


def get_decisao(alerta_id: str) -> dict | None:
    """Retorna a decisao registrada para um alerta, se houver."""
    return st.session_state.get(KEYS["decisoes"], {}).get(alerta_id)


def resumo_decisoes() -> dict:
    """Contadores das decisoes (para os KPIs da Sala de Alertas)."""
    decisoes = st.session_state.get(KEYS["decisoes"], {})
    contagem = {"Aprovado": 0, "Ajustado": 0, "Recusado": 0, "Pendente": 0}
    for d in decisoes.values():
        contagem[d["decisao"]] = contagem.get(d["decisao"], 0) + 1
    return contagem

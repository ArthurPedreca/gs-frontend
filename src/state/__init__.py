"""Camada de estado centralizado (st.session_state)."""

from .session import (
    KEYS,
    inicializar_estado,
    registrar_decisao,
    get_decisao,
    resumo_decisoes,
    ler_filtros,
)

__all__ = [
    "KEYS",
    "inicializar_estado",
    "registrar_decisao",
    "get_decisao",
    "resumo_decisoes",
    "ler_filtros",
]

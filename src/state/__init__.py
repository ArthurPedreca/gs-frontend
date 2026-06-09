"""Estado da sessao e acesso a dados com cache."""

from .session import (
    KEYS,
    inicializar_estado,
    registrar_decisao,
    get_decisao,
    resumo_decisoes,
    ler_filtros,
)

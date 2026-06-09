"""Componentes visuais reutilizaveis (design system).

Funcoes puras de apresentacao, sem regra de negocio, invocadas em VARIAS telas
com parametros diferentes - cumprindo o requisito de "componentizacao real".

Destaques de reuso:
    - ``kpi_card`` e ``linha_kpis`` aparecem no Panorama, no Mapa e no Risco IA.
    - ``badge`` e ``legenda_criticidade`` aparecem em praticamente todas as abas.
"""

from __future__ import annotations

import streamlit as st

from src.config import COR_POR_NIVEL, NIVEIS_CRITICIDADE, PALETA


def badge(texto: str, nivel: str) -> str:
    """Retorna o HTML de um selo colorido pela escala de criticidade."""
    cor = COR_POR_NIVEL.get(nivel, PALETA.text_muted)
    return f'<span class="badge" style="background:{cor}">{texto}</span>'


def kpi_card(col, label: str, valor: str, ajuda: str = "",
             nivel: str | None = None, delta: str | None = None,
             delta_bom: bool = True) -> None:
    """Renderiza um cartao de KPI dentro de uma coluna.

    Args:
        col: coluna do Streamlit onde desenhar.
        label: titulo curto do indicador.
        valor: valor formatado (string).
        ajuda: texto auxiliar (rodape do card).
        nivel: nivel de criticidade -> define a cor da borda (cores semanticas).
        delta: variacao opcional (ex.: "-23% vs 2024").
        delta_bom: se True, delta em verde; se False, em vermelho.
    """
    cor_borda = COR_POR_NIVEL.get(nivel, PALETA.brand) if nivel else PALETA.brand
    delta_html = ""
    if delta:
        cor_delta = PALETA.seguro if delta_bom else PALETA.critico
        delta_html = f'<div class="kpi-delta" style="color:{cor_delta}">{delta}</div>'
    ajuda_html = f'<div class="kpi-help">{ajuda}</div>' if ajuda else ""
    col.markdown(
        f"""
        <div class="kpi-card" style="border-left-color:{cor_borda}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{valor}</div>
            {delta_html}{ajuda_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def linha_kpis(itens: list[dict]) -> None:
    """Renderiza uma linha de cartoes de KPI a partir de uma lista de dicts."""
    cols = st.columns(len(itens))
    for col, item in zip(cols, itens):
        kpi_card(col, **item)


def cabecalho_secao(titulo: str, subtitulo: str = "") -> None:
    """Cabecalho padronizado de secao/aba."""
    sub = f'<p style="color:{PALETA.text_muted};margin:.1rem 0 .6rem">{subtitulo}</p>' \
        if subtitulo else ""
    st.markdown(
        f'<h3 style="margin-bottom:.1rem;color:{PALETA.text}">{titulo}</h3>{sub}',
        unsafe_allow_html=True,
    )


def legenda_criticidade(titulo: str = "Escala de criticidade") -> None:
    """Legenda das cores semanticas, reutilizada em varias abas."""
    itens = "".join(
        f'<span class="legenda-item"><span class="legenda-bola" '
        f'style="background:{cor}"></span>{nome}</span>'
        for nome, cor in NIVEIS_CRITICIDADE
    )
    st.markdown(
        f'<div style="margin:.2rem 0 .6rem"><span style="color:{PALETA.text_muted};'
        f'font-size:.78rem;font-weight:600;margin-right:10px">{titulo}:</span>'
        f'{itens}</div>',
        unsafe_allow_html=True,
    )


def rodape(fonte: str = "") -> None:
    """Rodape institucional com creditos de fonte de dados."""
    st.markdown(
        f'<div class="rodape">🔥 <b>BRASA</b> - Brasil Resiliente: Alerta e '
        f'Situacao Ambiental &nbsp;|&nbsp; Global Solution 2026/1 - Front-end em '
        f'Sistemas de IA &nbsp;|&nbsp; {fonte}</div>',
        unsafe_allow_html=True,
    )

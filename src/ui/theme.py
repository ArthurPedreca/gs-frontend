"""Design system da plataforma BRASA: tokens, CSS e cabecalho de marca.

Centraliza a identidade visual (cores semanticas, tipografia, espacamento) para
que todas as telas tenham aparencia consistente - um dos diferenciais pedidos
("design system proprio"). O CSS e injetado uma unica vez por rerun.
"""

from __future__ import annotations

import streamlit as st

from src.config import (
    APP_LONG_NAME,
    APP_NAME,
    APP_TAGLINE,
    NIVEIS_CRITICIDADE,
    PALETA,
)

# Template Plotly compartilhado por todos os graficos (ver ui/charts.py).
PLOTLY_TEMPLATE = "plotly_dark"


def configurar_pagina() -> None:
    """Configura a pagina (deve ser a 1a chamada Streamlit do app)."""
    st.set_page_config(
        page_title=f"{APP_NAME} | Central de Eventos Climaticos",
        page_icon="🔥",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def injetar_css() -> None:
    """Injeta o CSS do design system (tipografia, cards, badges, header)."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {{ font-family: 'Inter', sans-serif; }}

        .block-container {{ padding-top: 1.6rem; padding-bottom: 3rem; }}

        /* Cabecalho de marca */
        .brasa-header {{
            display: flex; align-items: center; gap: 16px;
            padding: 18px 22px; border-radius: 16px; margin-bottom: 8px;
            background: linear-gradient(120deg, {PALETA.surface} 0%, {PALETA.surface_2} 100%);
            border: 1px solid {PALETA.grid};
        }}
        .brasa-logo {{
            width: 46px; height: 46px; border-radius: 12px; flex: 0 0 auto;
            display: flex; align-items: center; justify-content: center;
            background: radial-gradient(circle at 30% 30%, {PALETA.brand_soft}, {PALETA.brand});
            font-size: 26px; box-shadow: 0 0 18px rgba(255,106,61,.45);
        }}
        .brasa-title {{ font-size: 1.55rem; font-weight: 800; letter-spacing: .5px;
            color: {PALETA.text}; line-height: 1.1; margin: 0; }}
        .brasa-title span {{ color: {PALETA.brand}; }}
        .brasa-sub {{ color: {PALETA.text_muted}; font-size: .86rem; margin: 2px 0 0; }}

        /* Cartao de metrica (KPI) reutilizavel */
        .kpi-card {{
            background: {PALETA.surface}; border: 1px solid {PALETA.grid};
            border-left: 5px solid {PALETA.brand}; border-radius: 14px;
            padding: 14px 16px; height: 100%;
        }}
        .kpi-label {{ color: {PALETA.text_muted}; font-size: .76rem;
            text-transform: uppercase; letter-spacing: .6px; font-weight: 600; }}
        .kpi-value {{ color: {PALETA.text}; font-size: 1.7rem; font-weight: 800;
            line-height: 1.15; margin-top: 2px; }}
        .kpi-delta {{ font-size: .78rem; font-weight: 600; margin-top: 2px; }}
        .kpi-help {{ color: {PALETA.text_muted}; font-size: .72rem; margin-top: 4px; }}

        /* Badge de criticidade (cores semanticas) */
        .badge {{
            display: inline-block; padding: 3px 12px; border-radius: 999px;
            font-size: .74rem; font-weight: 700; letter-spacing: .3px;
            color: #0b0b0b;
        }}

        /* Cartao de alerta (human-in-the-loop) */
        .alerta-card {{
            background: {PALETA.surface}; border: 1px solid {PALETA.grid};
            border-radius: 14px; padding: 16px 18px; margin-bottom: 6px;
        }}
        .alerta-titulo {{ font-weight: 700; font-size: 1.02rem; color: {PALETA.text}; }}
        .alerta-meta {{ color: {PALETA.text_muted}; font-size: .8rem; }}
        .alerta-rec {{ color: {PALETA.text}; font-size: .9rem; margin-top: 6px; }}

        .legenda-item {{ display: inline-flex; align-items: center; gap: 6px;
            margin-right: 14px; font-size: .8rem; color: {PALETA.text_muted}; }}
        .legenda-bola {{ width: 12px; height: 12px; border-radius: 50%; }}

        .rodape {{ color: {PALETA.text_muted}; font-size: .78rem;
            border-top: 1px solid {PALETA.grid}; padding-top: 12px; margin-top: 26px; }}

        [data-testid="stMetricValue"] {{ font-weight: 800; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_marca(subtitulo: str | None = None) -> None:
    """Renderiza o cabecalho de marca (logo + nome + tagline)."""
    sub = subtitulo or APP_TAGLINE
    st.markdown(
        f"""
        <div class="brasa-header">
            <div class="brasa-logo">🔥</div>
            <div>
                <p class="brasa-title">{APP_NAME}<span>.</span>
                    <span style="font-weight:500;font-size:.9rem;color:{PALETA.text_muted}">
                    {APP_LONG_NAME}</span></p>
                <p class="brasa-sub">{sub}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

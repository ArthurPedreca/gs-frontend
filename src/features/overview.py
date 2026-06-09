"""Tela 1 - Panorama Nacional (inicio do storytelling).

Abre com a visao macro: indicadores-chave cruzando as quatro fontes, a curva de
focos no tempo (com anomalias destacadas) e a distribuicao por bioma. O objetivo
e dar ao tomador de decisao o "estado da nacao" em poucos segundos.
"""

from __future__ import annotations

import streamlit as st

from src.config import PALETA
from src.pipelines.fire_pipeline import agregar_por_bioma, kpis
from src.pipelines.indicators_pipeline import indicadores_nacionais
from src.ui import charts
from src.ui.components import cabecalho_secao, legenda_criticidade, linha_kpis


def render(ctx: dict) -> None:
    cabecalho_secao(
        "Panorama Nacional",
        "Visao consolidada dos eventos climaticos extremos no Brasil em tempo (quase) real.",
    )

    ind = indicadores_nacionais(ctx["focos_filtrados"], ctx["seca"], ctx["ar"], ctx["risco"])
    k = kpis(ctx["focos_filtrados"])

    linha_kpis([
        {"label": "Focos no periodo", "valor": f"{ind['focos_total']:,}".replace(",", "."),
         "ajuda": "Deteccoes no recorte atual", "nivel": "Alerta",
         "delta": "-23% vs 2024", "delta_bom": True},
        {"label": "Focos criticos", "valor": f"{ind['focos_criticos']:,}".replace(",", "."),
         "ajuda": "RiscoFogo >= 70%", "nivel": "Critico"},
        {"label": "UFs em seca extrema", "valor": str(ind["ufs_seca_extrema"]),
         "ajuda": "Categoria S3/S4 (Monitor de Secas)", "nivel": "Critico"},
        {"label": "Cidades com ar ruim+", "valor": str(ind["cidades_ar_ruim"]),
         "ajuda": "IQAr acima do limiar de alerta", "nivel": "Alerta"},
        {"label": "Maior risco previsto", "valor": ind["uf_maior_risco"],
         "ajuda": f"Modelo IA: {ind['prob_maior_risco']*100:.0f}% de risco",
         "nivel": "Emergencia"},
    ])

    st.markdown("")
    legenda_criticidade()

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("##### Evolucao diaria dos focos de calor")
        st.caption("Marcadores ✕ indicam dias com pico anomalo (deteccao automatica).")
        fig = charts.serie_temporal(
            ctx["serie"], y="focos", cor=PALETA.brand, anomalias=ctx["serie"])
        st.plotly_chart(fig, width="stretch")
    with col2:
        st.markdown("##### Focos por bioma")
        st.caption("Cerrado e Caatinga concentram a maior parte das deteccoes.")
        fig_b = charts.rosca(agregar_por_bioma(ctx["focos_filtrados"]),
                             nomes="bioma", valores="focos")
        st.plotly_chart(fig_b, width="stretch")

    # Narrativa de dados: liga os numeros a uma leitura acionavel.
    st.info(
        f"**Leitura rapida:** o bioma mais pressionado agora e **{k['bioma_critico']}** "
        f"e a UF com mais focos e **{k['uf_critica']}**. "
        f"O modelo de IA aponta **{ind['uf_maior_risco']}** como o territorio de maior "
        f"risco iminente de incendio. Use as abas ao lado para descer do panorama "
        f"nacional ate o foco individual e, ao final, aprovar as acoes na **Sala de Alertas**.",
        icon="🧭",
    )

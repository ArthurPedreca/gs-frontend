"""Panorama nacional."""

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
        "Visao geral dos eventos climaticos extremos no Brasil.",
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
         "ajuda": "Categoria S3/S4", "nivel": "Critico"},
        {"label": "Cidades com ar ruim+", "valor": str(ind["cidades_ar_ruim"]),
         "ajuda": "IQAr acima do limiar", "nivel": "Alerta"},
        {"label": "Maior risco previsto", "valor": ind["uf_maior_risco"],
         "ajuda": f"Modelo: {ind['prob_maior_risco']*100:.0f}% de risco",
         "nivel": "Emergencia"},
    ])

    st.markdown("")
    legenda_criticidade()

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("##### Evolucao diaria dos focos de calor")
        fig = charts.serie_temporal(
            ctx["serie"], y="focos", cor=PALETA.brand, anomalias=ctx["serie"])
        st.plotly_chart(fig, width="stretch")
    with col2:
        st.markdown("##### Focos por bioma")
        fig_b = charts.rosca(agregar_por_bioma(ctx["focos_filtrados"]),
                             nomes="bioma", valores="focos")
        st.plotly_chart(fig_b, width="stretch")

    st.info(
        f"Bioma mais pressionado agora: **{k['bioma_critico']}**. "
        f"UF com mais focos: **{k['uf_critica']}**. "
        f"Maior risco previsto pelo modelo: **{ind['uf_maior_risco']}**.",
        icon="🧭",
    )

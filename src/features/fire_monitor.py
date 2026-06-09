"""Tela 2 - Monitoramento de Queimadas (detalhe geografico).

Aprofunda o panorama no espaco: um mapa interativo (Plotly) onde cada ponto e um
foco, colorido pelo risco e dimensionado pelo FRP. Acompanham o ranking de UFs e
os municipios mais criticos do recorte atual.
"""

from __future__ import annotations

import streamlit as st

from src.pipelines.fire_pipeline import agregar_por_estado, kpis, top_municipios
from src.ui import charts
from src.ui.components import cabecalho_secao, legenda_criticidade, linha_kpis


def render(ctx: dict) -> None:
    df = ctx["focos_filtrados"]
    cabecalho_secao(
        "Monitoramento de Queimadas",
        "Cada ponto e um foco de calor detectado por satelite. Passe o mouse para "
        "detalhes; use o scroll para dar zoom.",
    )

    k = kpis(df)
    linha_kpis([
        {"label": "Focos no mapa", "valor": f"{k['focos']:,}".replace(",", "."),
         "nivel": "Alerta"},
        {"label": "Focos criticos", "valor": f"{k['criticos']:,}".replace(",", "."),
         "ajuda": "RiscoFogo >= 70%", "nivel": "Critico"},
        {"label": "FRP maximo", "valor": f"{k['frp_max']:.0f} MW",
         "ajuda": "Potencia radiativa do fogo", "nivel": "Critico"},
        {"label": "UF mais critica", "valor": k["uf_critica"], "nivel": "Emergencia"},
    ])

    legenda_criticidade("Risco do foco")
    st.plotly_chart(charts.mapa_focos(df), width="stretch")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("##### Ranking de UFs por numero de focos")
        por_uf = agregar_por_estado(df).head(12)
        st.plotly_chart(
            charts.barras_ranking(por_uf, x="focos", y="uf", cor_valor="risco_medio"),
            width="stretch")
    with col2:
        st.markdown("##### Municipios mais criticos")
        st.dataframe(
            top_municipios(df, 12).rename(columns={
                "municipio": "Municipio", "uf": "UF", "focos": "Focos",
                "risco_medio": "Risco medio"}),
            width="stretch", hide_index=True)

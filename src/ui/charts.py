"""Graficos reutilizaveis (Plotly interativo + Matplotlib complementar).

Todas as funcoes recebem ``DataFrame`` ja transformado pelas ``pipelines`` e
devolvem uma figura, sem tocar no ``session_state``. O tema e aplicado de forma
central (``_tema``) garantindo identidade visual consistente.

Plotly cobre o requisito de grafico interativo (hover + zoom). Matplotlib entra
como grafico complementar (heatmap bioma x semana).
"""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")  # backend nao-interativo (renderiza para o Streamlit)
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import ESCALA_RISCO, PALETA

# Colorscale continua a partir da escala semantica (0=seguro -> 1=emergencia).
COLORSCALE_RISCO = [[pos, cor] for pos, cor in ESCALA_RISCO]


def _tema(fig: go.Figure, altura: int = 360) -> go.Figure:
    """Aplica o tema visual do BRASA a uma figura Plotly."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=PALETA.text, family="Inter, sans-serif", size=13),
        margin=dict(l=10, r=10, t=40, b=10),
        height=altura,
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(font_size=12),
    )
    fig.update_xaxes(gridcolor=PALETA.grid, zeroline=False)
    fig.update_yaxes(gridcolor=PALETA.grid, zeroline=False)
    return fig


def _figura_vazia(msg: str = "Sem dados para o filtro atual") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, showarrow=False,
                       font=dict(color=PALETA.text_muted, size=14))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _tema(fig, 320)


# ---------------------------------------------------------------------------
# Mapa de focos (Plotly - interativo, hover + zoom) - REQUISITO
# ---------------------------------------------------------------------------
def mapa_focos(df: pd.DataFrame, altura: int = 520) -> go.Figure:
    """Mapa geografico dos focos, colorido pelo risco e dimensionado pelo FRP."""
    if df.empty:
        return _figura_vazia("Nenhum foco no recorte selecionado")
    amostra = df if len(df) <= 4000 else df.sample(4000, random_state=42)
    fig = px.scatter_mapbox(
        amostra, lat="latitude", lon="longitude",
        color="risco_fogo", size="frp", size_max=16,
        color_continuous_scale=COLORSCALE_RISCO, range_color=(0, 1),
        hover_name="municipio",
        hover_data={"estado": True, "bioma": True, "satelite": True,
                    "risco_fogo": ":.2f", "frp": ":.0f",
                    "dias_sem_chuva": True, "latitude": False, "longitude": False},
        zoom=3.1, center=dict(lat=-14.5, lon=-53.0),
    )
    fig.update_layout(
        mapbox_style="open-street-map",
        margin=dict(l=0, r=0, t=0, b=0), height=altura,
        coloraxis_colorbar=dict(title="Risco"),
        paper_bgcolor="rgba(0,0,0,0)", font=dict(color=PALETA.text),
    )
    return fig


# ---------------------------------------------------------------------------
# Serie temporal (Plotly) - reutilizada no Panorama e em Analises
# ---------------------------------------------------------------------------
def serie_temporal(df: pd.DataFrame, y: str = "focos", titulo: str = "",
                   cor: str | None = None, anomalias: pd.DataFrame | None = None,
                   altura: int = 340) -> go.Figure:
    """Linha temporal generica. Marca anomalias em vermelho quando fornecidas."""
    if df.empty:
        return _figura_vazia()
    cor = cor or PALETA.brand
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["data"], y=df[y], mode="lines", name=y,
        line=dict(color=cor, width=2.4), fill="tozeroy",
        fillcolor="rgba(255,106,61,.12)"))
    if anomalias is not None and not anomalias.empty and "anomalia" in anomalias:
        pts = anomalias[anomalias["anomalia"]]
        if not pts.empty:
            fig.add_trace(go.Scatter(
                x=pts["data"], y=pts[y], mode="markers", name="Anomalia",
                marker=dict(color=PALETA.critico, size=11, symbol="x",
                            line=dict(width=1, color="white"))))
    fig.update_layout(title=titulo, showlegend=anomalias is not None)
    return _tema(fig, altura)


# ---------------------------------------------------------------------------
# Ranking de barras (Plotly) - reutilizado por UF e por bioma
# ---------------------------------------------------------------------------
def barras_ranking(df: pd.DataFrame, x: str, y: str, titulo: str = "",
                   cor_valor: str | None = None, altura: int = 340) -> go.Figure:
    """Barras horizontais ordenadas; cor por valor (escala de risco) opcional."""
    if df.empty:
        return _figura_vazia()
    d = df.sort_values(x)
    if cor_valor:
        fig = px.bar(d, x=x, y=y, orientation="h", color=cor_valor,
                     color_continuous_scale=COLORSCALE_RISCO, range_color=(0, 1))
    else:
        fig = px.bar(d, x=x, y=y, orientation="h")
        fig.update_traces(marker_color=PALETA.brand)
    fig.update_layout(title=titulo, coloraxis_colorbar=dict(title="Risco"))
    return _tema(fig, altura)


# ---------------------------------------------------------------------------
# Rosca por bioma (Plotly)
# ---------------------------------------------------------------------------
def rosca(df: pd.DataFrame, nomes: str, valores: str, titulo: str = "",
          altura: int = 340) -> go.Figure:
    """Grafico de rosca (distribuicao por categoria)."""
    if df.empty:
        return _figura_vazia()
    fig = px.pie(df, names=nomes, values=valores, hole=0.55,
                 color_discrete_sequence=px.colors.sequential.Oranges_r)
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(title=titulo)
    return _tema(fig, altura)


# ---------------------------------------------------------------------------
# Gauge de risco (Plotly) - usado no Risco IA
# ---------------------------------------------------------------------------
def gauge_risco(prob: float, titulo: str = "Risco previsto", altura: int = 260) -> go.Figure:
    """Medidor (0-100%) com faixas coloridas pela escala semantica."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=round(prob * 100, 1),
        number={"suffix": "%"},
        title={"text": titulo, "font": {"size": 15}},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": PALETA.text},
            "steps": [
                {"range": [0, 40], "color": PALETA.seguro},
                {"range": [40, 60], "color": PALETA.atencao},
                {"range": [60, 75], "color": PALETA.alerta},
                {"range": [75, 88], "color": PALETA.critico},
                {"range": [88, 100], "color": PALETA.emergencia},
            ],
            "threshold": {"line": {"color": "white", "width": 3},
                          "thickness": 0.8, "value": round(prob * 100, 1)},
        },
    ))
    return _tema(fig, altura)


# ---------------------------------------------------------------------------
# Heatmap bioma x semana (Matplotlib) - grafico COMPLEMENTAR
# ---------------------------------------------------------------------------
def heatmap_bioma_semana(matriz: pd.DataFrame):
    """Heatmap (Matplotlib) da intensidade de focos por bioma ao longo das semanas."""
    fig, ax = plt.subplots(figsize=(9, 3.4))
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")
    if matriz is None or matriz.empty:
        ax.text(0.5, 0.5, "Sem dados", ha="center", va="center", color=PALETA.text_muted)
        ax.axis("off")
        return fig

    im = ax.imshow(matriz.values, aspect="auto", cmap="inferno")
    ax.set_yticks(range(len(matriz.index)))
    ax.set_yticklabels(matriz.index, color=PALETA.text, fontsize=9)
    semanas = [d.strftime("%d/%m") for d in matriz.columns]
    passo = max(1, len(semanas) // 12)
    ax.set_xticks(range(0, len(semanas), passo))
    ax.set_xticklabels(semanas[::passo], color=PALETA.text, fontsize=8, rotation=45, ha="right")
    ax.set_title("Focos por bioma x semana", color=PALETA.text, fontsize=11)
    cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
    cbar.ax.tick_params(colors=PALETA.text)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.tight_layout()
    return fig

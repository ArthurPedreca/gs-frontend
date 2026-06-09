"""Pipeline de focos de calor: filtros e agregacoes.

Concentra toda a regra de transformacao dos focos vindos do ``fire_provider``.
A funcao ``aplicar_filtros`` e o coracao reativo do dashboard: traduz o estado
dos filtros (datas, UF, bioma, satelite, risco minimo) em um recorte do
``DataFrame``. As agregacoes alimentam os graficos e KPIs.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import datetime as dt

import pandas as pd

from src.config import LIMIARES


@dataclass
class FiltrosFogo:
    """Estado dos filtros aplicaveis aos focos (espelha a sidebar)."""
    data_inicio: dt.date | None = None
    data_fim: dt.date | None = None
    ufs: list[str] = field(default_factory=list)
    biomas: list[str] = field(default_factory=list)
    satelites: list[str] = field(default_factory=list)
    risco_min: float = 0.0


def aplicar_filtros(df: pd.DataFrame, f: FiltrosFogo) -> pd.DataFrame:
    """Aplica os filtros interativos e devolve o recorte correspondente."""
    out = df
    if f.data_inicio is not None:
        out = out[out["data"] >= pd.Timestamp(f.data_inicio)]
    if f.data_fim is not None:
        out = out[out["data"] <= pd.Timestamp(f.data_fim)]
    if f.ufs:
        out = out[out["uf"].isin(f.ufs)]
    if f.biomas:
        out = out[out["bioma"].isin(f.biomas)]
    if f.satelites:
        out = out[out["satelite"].isin(f.satelites)]
    if f.risco_min > 0:
        out = out[out["risco_fogo"] >= f.risco_min]
    return out.reset_index(drop=True)


def serie_diaria(df: pd.DataFrame) -> pd.DataFrame:
    """Serie temporal diaria: contagem de focos e risco medio."""
    if df.empty:
        return pd.DataFrame(columns=["data", "focos", "risco_medio", "frp_medio"])
    g = df.groupby("data").agg(
        focos=("risco_fogo", "size"),
        risco_medio=("risco_fogo", "mean"),
        frp_medio=("frp", "mean"),
    ).reset_index()
    g["risco_medio"] = g["risco_medio"].round(3)
    g["frp_medio"] = g["frp_medio"].round(1)
    return g


def agregar_por_estado(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega focos por UF (para ranking e mapa de calor por estado)."""
    if df.empty:
        return pd.DataFrame(columns=["uf", "estado", "regiao", "focos",
                                     "risco_medio", "frp_medio", "criticos"])
    g = df.groupby(["uf", "estado", "regiao"]).agg(
        focos=("risco_fogo", "size"),
        risco_medio=("risco_fogo", "mean"),
        frp_medio=("frp", "mean"),
        criticos=("risco_fogo", lambda s: int((s >= LIMIARES.risco_fogo_alerta).sum())),
    ).reset_index()
    g["risco_medio"] = g["risco_medio"].round(3)
    g["frp_medio"] = g["frp_medio"].round(1)
    return g.sort_values("focos", ascending=False).reset_index(drop=True)


def agregar_por_bioma(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega focos por bioma."""
    if df.empty:
        return pd.DataFrame(columns=["bioma", "focos", "risco_medio"])
    g = df.groupby("bioma").agg(
        focos=("risco_fogo", "size"),
        risco_medio=("risco_fogo", "mean"),
    ).reset_index()
    g["risco_medio"] = g["risco_medio"].round(3)
    return g.sort_values("focos", ascending=False).reset_index(drop=True)


def top_municipios(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Ranking dos municipios com mais focos no recorte atual."""
    if df.empty:
        return pd.DataFrame(columns=["municipio", "uf", "focos", "risco_medio"])
    g = df.groupby(["municipio", "uf"]).agg(
        focos=("risco_fogo", "size"),
        risco_medio=("risco_fogo", "mean"),
    ).reset_index()
    g["risco_medio"] = g["risco_medio"].round(3)
    return g.sort_values("focos", ascending=False).head(n).reset_index(drop=True)


def matriz_bioma_semana(df: pd.DataFrame) -> pd.DataFrame:
    """Matriz bioma x semana (para o heatmap Matplotlib complementar)."""
    if df.empty:
        return pd.DataFrame()
    tmp = df.copy()
    tmp["semana"] = tmp["data"].dt.to_period("W").apply(lambda p: p.start_time)
    matriz = tmp.pivot_table(index="bioma", columns="semana",
                             values="risco_fogo", aggfunc="size", fill_value=0)
    return matriz


def kpis(df: pd.DataFrame) -> dict:
    """Indicadores-resumo do recorte atual (usado nos cards de KPI)."""
    if df.empty:
        return {"focos": 0, "criticos": 0, "risco_medio": 0.0,
                "frp_max": 0.0, "uf_critica": "-", "bioma_critico": "-"}
    por_uf = agregar_por_estado(df)
    por_bioma = agregar_por_bioma(df)
    return {
        "focos": int(len(df)),
        "criticos": int((df["risco_fogo"] >= LIMIARES.risco_fogo_alerta).sum()),
        "risco_medio": round(float(df["risco_fogo"].mean()), 3),
        "frp_max": round(float(df["frp"].max()), 1),
        "uf_critica": por_uf.iloc[0]["estado"] if not por_uf.empty else "-",
        "bioma_critico": por_bioma.iloc[0]["bioma"] if not por_bioma.empty else "-",
    }


if __name__ == "__main__":
    from src.providers import get_focos

    focos = get_focos()
    recorte = aplicar_filtros(focos, FiltrosFogo(risco_min=0.7))
    print(f"Total de focos: {len(focos):,} | criticos (risco>=0.7): {len(recorte):,}")
    print("\nKPIs:", kpis(focos))
    print("\nTop 5 estados:")
    print(agregar_por_estado(focos).head(5).to_string(index=False))

"""Seca por estado, no formato do Monitor de Secas (ANA).

Categorias de S0 (fraca) a S4 (excepcional). A situacao do mes atual usa os
valores de nov/2025; os meses anteriores sao um historico aproximado.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

from src.config import RANDOM_SEED, SECA_LABEL, SECA_NIVEL, UFS

_ORDEM = ["", "S0", "S1", "S2", "S3", "S4"]


def get_seca(meses: int = 6, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Panorama de seca por UF com historico mensal."""
    rng = np.random.default_rng(seed + 7)
    hoje = dt.date.today().replace(day=1)
    competencias = pd.date_range(end=hoje, periods=meses, freq="MS")

    linhas = []
    for uf in UFS:
        cat_atual_idx = _ORDEM.index(uf.seca_cat) if uf.seca_cat in _ORDEM else 0
        pct_atual = uf.seca_pct
        for i, comp in enumerate(competencias):
            recuo = (len(competencias) - 1 - i)
            idx = max(0, cat_atual_idx - rng.integers(0, max(1, recuo)))
            categoria = _ORDEM[idx]
            pct = float(np.clip(pct_atual - recuo * rng.uniform(3, 9), 0, 100))
            if i == len(competencias) - 1:  # mes atual
                categoria, pct = uf.seca_cat, float(pct_atual)
            linhas.append({
                "data": comp,
                "uf": uf.sigla,
                "estado": uf.nome,
                "regiao": uf.regiao,
                "categoria": categoria,
                "rotulo": SECA_LABEL[categoria],
                "nivel": SECA_NIVEL[categoria],
                "pct_territorio": round(pct, 1),
            })

    return pd.DataFrame(linhas)


if __name__ == "__main__":
    df = get_seca()
    atual = df[df["data"] == df["data"].max()]
    print("Panorama de seca (mes atual):")
    print(atual.sort_values("pct_territorio", ascending=False)
          [["uf", "categoria", "rotulo", "pct_territorio"]].head(12).to_string(index=False))

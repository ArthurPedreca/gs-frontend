"""Provider de seca - replica o Monitor de Secas (ANA).

O Monitor de Secas classifica o territorio em categorias de intensidade:
``S0`` (fraca), ``S1`` (moderada), ``S2`` (grave), ``S3`` (extrema) e
``S4`` (excepcional). As categorias por UF aqui refletem o panorama real de
nov/2025 (8 UFs com 100% do territorio sob seca). Sobre essa base, o provider
sintetiza um pequeno historico mensal para permitir analise de tendencia.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

from src.config import RANDOM_SEED, SECA_LABEL, SECA_NIVEL, UFS

# Ordem das categorias para "andar" no historico.
_ORDEM = ["", "S0", "S1", "S2", "S3", "S4"]


def get_seca(meses: int = 6, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Retorna o panorama de seca por UF com historico mensal.

    Args:
        meses: quantidade de meses de historico (terminando no mes atual).
        seed: semente para reprodutibilidade.

    Returns:
        DataFrame com colunas: data, uf, estado, regiao, categoria, rotulo,
        nivel, pct_territorio.
    """
    rng = np.random.default_rng(seed + 7)
    hoje = dt.date.today().replace(day=1)
    competencias = pd.date_range(end=hoje, periods=meses, freq="MS")

    linhas = []
    for uf in UFS:
        cat_atual_idx = _ORDEM.index(uf.seca_cat) if uf.seca_cat in _ORDEM else 0
        pct_atual = uf.seca_pct
        for i, comp in enumerate(competencias):
            # Reconstroi um historico que converge para a situacao atual:
            # meses anteriores tendem a ser um pouco menos severos.
            recuo = (len(competencias) - 1 - i)
            idx = max(0, cat_atual_idx - rng.integers(0, max(1, recuo)))
            categoria = _ORDEM[idx]
            pct = float(np.clip(pct_atual - recuo * rng.uniform(3, 9), 0, 100))
            if i == len(competencias) - 1:  # mes corrente = valor calibrado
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
    print("Panorama de seca (mes corrente):")
    print(atual.sort_values("pct_territorio", ascending=False)
          [["uf", "categoria", "rotulo", "pct_territorio"]].head(12).to_string(index=False))

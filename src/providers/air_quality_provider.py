"""Qualidade do ar (IQAr) por cidade.

A fumaca das queimadas piora o ar, entao o indice cresce junto com o peso de
fogo do estado.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import RANDOM_SEED, UF_POR_SIGLA, classificar_iqar

ESTACOES = {
    "Sao Paulo": "SP", "Rio de Janeiro": "RJ", "Brasilia": "DF",
    "Cuiaba": "MT", "Campo Grande": "MS", "Porto Velho": "RO",
    "Rio Branco": "AC", "Manaus": "AM", "Belem": "PA", "Palmas": "TO",
    "Sao Luis": "MA", "Teresina": "PI", "Fortaleza": "CE", "Goiania": "GO",
    "Belo Horizonte": "MG", "Salvador": "BA", "Recife": "PE",
    "Porto Alegre": "RS", "Curitiba": "PR",
}

_POLUENTES = ["MP2.5", "MP10", "O3", "NO2", "CO", "SO2"]


def get_qualidade_ar(seed: int = RANDOM_SEED) -> pd.DataFrame:
    """IQAr atual por estacao de monitoramento."""
    rng = np.random.default_rng(seed + 13)
    linhas = []
    for cidade, sigla in ESTACOES.items():
        uf = UF_POR_SIGLA[sigla]
        base = 25 + uf.peso_fogo * 9 + rng.normal(0, 12)
        iqar = int(np.clip(base, 8, 380))
        faixa = classificar_iqar(iqar)
        pm25 = round(max(3.0, iqar * 0.55 + rng.normal(0, 4)), 1)
        poluente = "MP2.5" if iqar > 80 else rng.choice(_POLUENTES)
        linhas.append({
            "cidade": cidade,
            "uf": sigla,
            "estado": uf.nome,
            "latitude": round(uf.lat + rng.normal(0, 0.2), 4),
            "longitude": round(uf.lon + rng.normal(0, 0.2), 4),
            "iqar": iqar,
            "pm25": pm25,
            "poluente": poluente,
            "categoria": faixa.nome,
            "cor": faixa.cor,
            "nivel": faixa.nivel,
        })
    return pd.DataFrame(linhas).sort_values("iqar", ascending=False).reset_index(drop=True)


if __name__ == "__main__":
    df = get_qualidade_ar()
    print("Qualidade do ar por estacao:")
    print(df[["cidade", "iqar", "categoria", "pm25", "poluente"]].to_string(index=False))

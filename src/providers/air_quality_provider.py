"""Provider de qualidade do ar - replica o IQAr (CONAMA 506/2024).

Gera o Indice de Qualidade do Ar por cidade monitorada. A fumaca das queimadas
e um dos principais vetores de piora do ar: por isso o indice e correlacionado
ao peso de fogo da UF, reproduzindo o que se observa na pratica (capitais
proximas a arcos de queimada com ar "ruim" a "pessimo").
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import RANDOM_SEED, UF_POR_SIGLA, classificar_iqar

# Cidades monitoradas (capitais e polos relevantes) -> UF.
ESTACOES = {
    "Sao Paulo": "SP", "Rio de Janeiro": "RJ", "Brasilia": "DF",
    "Cuiaba": "MT", "Campo Grande": "MS", "Porto Velho": "RO",
    "Rio Branco": "AC", "Manaus": "AM", "Belem": "PA", "Palmas": "TO",
    "Sao Luis": "MA", "Teresina": "PI", "Fortaleza": "CE", "Goiania": "GO",
    "Belo Horizonte": "MG", "Salvador": "BA", "Recife": "PE",
    "Porto Alegre": "RS", "Curitiba": "PR",
}

# Poluente predominante quando o ar piora por queimada x por trafego urbano.
_POLUENTES = ["MP2.5", "MP10", "O3", "NO2", "CO", "SO2"]


def get_qualidade_ar(seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Retorna o IQAr atual por estacao de monitoramento.

    Returns:
        DataFrame com: cidade, uf, estado, latitude, longitude, iqar, pm25,
        poluente, categoria, cor, nivel.
    """
    rng = np.random.default_rng(seed + 13)
    linhas = []
    for cidade, sigla in ESTACOES.items():
        uf = UF_POR_SIGLA[sigla]
        # Base do indice cresce com o peso de fogo do estado (fumaca).
        base = 25 + uf.peso_fogo * 9 + rng.normal(0, 12)
        iqar = int(np.clip(base, 8, 380))
        faixa = classificar_iqar(iqar)
        # MP2.5 (ug/m3) coerente com o indice.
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
    print("Qualidade do ar por estacao (pior -> melhor):")
    print(df[["cidade", "iqar", "categoria", "pm25", "poluente"]].to_string(index=False))

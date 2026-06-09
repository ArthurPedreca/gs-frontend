"""Provider meteorologico - variaveis climaticas por UF.

Entrega as variaveis que alimentam o modelo de risco de fogo (temperatura,
umidade relativa, vento, dias sem chuva). O schema imita o que se obteria de
uma API como INMET/Open-Meteo agregada por UF. Em producao, trocar a geracao
sintetica por uma chamada HTTP mantendo as mesmas colunas.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import RANDOM_SEED, UFS


def get_meteorologia(seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Retorna a condicao meteorologica atual agregada por UF.

    Returns:
        DataFrame com: uf, estado, regiao, bioma, temperatura, umidade,
        vento_kmh, dias_sem_chuva, precip_7d.
    """
    rng = np.random.default_rng(seed + 21)
    linhas = []
    for uf in UFS:
        # Biomas secos -> mais quentes, menos umidos e mais dias sem chuva.
        quente = uf.bioma in ("Caatinga", "Cerrado", "Pantanal")
        temperatura = round(rng.normal(34 if quente else 28, 2.5), 1)
        umidade = round(np.clip(rng.normal(28 if quente else 55, 8), 8, 95), 1)
        vento = round(np.clip(rng.normal(14, 5), 2, 45), 1)
        dias_sem_chuva = int(np.clip(
            rng.poisson(28 if quente else 10) + uf.peso_fogo, 0, 95))
        precip_7d = round(0.0 if dias_sem_chuva > 7 else rng.exponential(6), 1)
        linhas.append({
            "uf": uf.sigla,
            "estado": uf.nome,
            "regiao": uf.regiao,
            "bioma": uf.bioma,
            "temperatura": temperatura,
            "umidade": umidade,
            "vento_kmh": vento,
            "dias_sem_chuva": dias_sem_chuva,
            "precip_7d": precip_7d,
        })
    return pd.DataFrame(linhas)


if __name__ == "__main__":
    df = get_meteorologia()
    print("Condicao meteorologica por UF:")
    print(df.sort_values("dias_sem_chuva", ascending=False).head(10).to_string(index=False))

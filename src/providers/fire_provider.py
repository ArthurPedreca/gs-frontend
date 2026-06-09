"""Focos de calor no formato do BDQueimadas (INPE).

Gera os focos de forma simulada, mas com os mesmos campos do CSV do INPE e
distribuicao por bioma/UF parecida com a de 2025. Seed fixa para repetir sempre
o mesmo resultado.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

from src.config import (
    DEFAULT_WINDOW_DAYS,
    RANDOM_SEED,
    SATELITES,
    SATELITE_REFERENCIA,
    UFS,
)

MUNICIPIOS = {
    "AC": ["Rio Branco", "Feijo", "Sena Madureira"],
    "AM": ["Apui", "Labrea", "Manicore", "Humaita"],
    "AP": ["Laranjal do Jari", "Macapa"],
    "PA": ["Altamira", "Sao Felix do Xingu", "Novo Progresso", "Maraba"],
    "RO": ["Porto Velho", "Buritis", "Machadinho d'Oeste"],
    "RR": ["Mucajai", "Iracema", "Boa Vista"],
    "TO": ["Lagoa da Confusao", "Pium", "Formoso do Araguaia", "Palmas"],
    "MA": ["Balsas", "Riachao", "Grajau", "Acailandia"],
    "PI": ["Bom Jesus", "Uruçui", "Gilbues", "Corrente"],
    "CE": ["Crateus", "Taua", "Quixeramobim"],
    "RN": ["Mossoro", "Caico", "Apodi"],
    "PB": ["Patos", "Cajazeiras", "Sousa"],
    "PE": ["Petrolina", "Serra Talhada", "Salgueiro"],
    "AL": ["Delmiro Gouveia", "Arapiraca"],
    "SE": ["Pocao do Mocambo", "Nossa Senhora da Gloria"],
    "BA": ["Barreiras", "Formosa do Rio Preto", "Correntina", "Sao Desiderio"],
    "MT": ["Querencia", "Agua Boa", "Gaucha do Norte", "Nova Ubirata"],
    "MS": ["Corumba", "Aquidauana", "Porto Murtinho"],
    "GO": ["Cavalcante", "Niquelandia", "Mineiros"],
    "DF": ["Brasilia"],
    "MG": ["Januaria", "Buritizeiro", "Formoso", "Unai"],
    "SP": ["Ribeirao Preto", "Aracatuba", "Barretos"],
    "RJ": ["Campos dos Goytacazes", "Macae"],
    "ES": ["Linhares", "Sao Mateus"],
    "PR": ["Guarapuava", "Ponta Grossa"],
    "SC": ["Lages", "Cacador"],
    "RS": ["Uruguaiana", "Alegrete", "Santana do Livramento"],
}


def _amostrar_focos_uf(uf, n: int, datas, rng) -> dict:
    lat = np.clip(uf.lat + rng.normal(0, 1.6, n), -33.8, 5.3)
    lon = np.clip(uf.lon + rng.normal(0, 1.6, n), -74.0, -34.8)

    # mais dias sem chuva -> mais risco; Caatinga e Cerrado secam mais
    base_estiagem = {"Caatinga": 26, "Cerrado": 22, "Pantanal": 18,
                     "Amazonia": 12, "Mata Atlantica": 8, "Pampa": 6}
    dias_sem_chuva = np.clip(
        rng.poisson(base_estiagem.get(uf.bioma, 12), n), 0, 90
    ).astype(int)

    precipitacao = np.where(
        dias_sem_chuva > 0, 0.0, np.round(rng.exponential(4, n), 1)
    )

    risco = np.clip(0.25 + dias_sem_chuva / 60 + rng.normal(0, 0.12, n), 0.02, 0.99)
    risco = np.round(risco, 2)

    frp = np.round(rng.gamma(shape=2.0, scale=15 + 60 * risco), 1)

    municipios = rng.choice(MUNICIPIOS.get(uf.sigla, [uf.nome]), n)
    pesos_sat = np.array([0.45 if s == SATELITE_REFERENCIA else 0.55 / (len(SATELITES) - 1)
                          for s in SATELITES])
    satelites = rng.choice(SATELITES, n, p=pesos_sat / pesos_sat.sum())

    horas = rng.choice(datas, n)

    return {
        "data_hora": horas,
        "satelite": satelites,
        "pais": "Brasil",
        "estado": uf.nome,
        "uf": uf.sigla,
        "regiao": uf.regiao,
        "municipio": municipios,
        "bioma": uf.bioma,
        "dias_sem_chuva": dias_sem_chuva,
        "precipitacao": precipitacao,
        "risco_fogo": risco,
        "latitude": np.round(lat, 4),
        "longitude": np.round(lon, 4),
        "frp": frp,
    }


def get_focos(
    janela_dias: int = DEFAULT_WINDOW_DAYS,
    total_focos: int = 9000,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Retorna os focos de calor do periodo."""
    rng = np.random.default_rng(seed)

    hoje = dt.date.today()
    inicio = hoje - dt.timedelta(days=janela_dias)
    # mais focos no fim da janela (pico da seca)
    dias = pd.date_range(inicio, hoje, freq="D")
    sazonal = np.linspace(0.6, 1.6, len(dias)) ** 2
    sazonal = sazonal / sazonal.sum()

    pesos = np.array([uf.peso_fogo for uf in UFS])
    pesos = pesos / pesos.sum()
    focos_por_uf = rng.multinomial(total_focos, pesos)

    blocos = []
    for uf, n in zip(UFS, focos_por_uf):
        if n == 0:
            continue
        datas = rng.choice(dias.to_numpy(), size=int(n), p=sazonal)
        bloco = _amostrar_focos_uf(uf, int(n), datas, rng)
        bloco["data_hora"] = datas
        blocos.append(pd.DataFrame(bloco))

    df = pd.concat(blocos, ignore_index=True)
    df["data_hora"] = pd.to_datetime(df["data_hora"])
    df["data"] = df["data_hora"].dt.normalize()
    return df.sort_values("data_hora").reset_index(drop=True)


if __name__ == "__main__":
    amostra = get_focos()
    print(f"Focos simulados: {len(amostra):,}")
    print(amostra.head(8).to_string(index=False))
    print("\nFocos por bioma:")
    print(amostra["bioma"].value_counts().to_string())

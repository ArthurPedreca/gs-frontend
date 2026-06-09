"""Constantes de dominio, cores e dados de referencia."""

from __future__ import annotations

from dataclasses import dataclass

# Identidade do sistema
APP_NAME = "BRASA"
APP_LONG_NAME = "Brasil Resiliente: Alerta e Situacao Ambiental"
APP_TAGLINE = "Do foco ao panorama - inteligencia para eventos climaticos extremos."
APP_VERSION = "1.0.0"

RANDOM_SEED = 42
DEFAULT_WINDOW_DAYS = 120


@dataclass(frozen=True)
class Paleta:
    bg: str = "#0E1117"
    surface: str = "#161B2E"
    surface_2: str = "#1E2640"
    grid: str = "#2A3350"
    text: str = "#E6EAF2"
    text_muted: str = "#94A3B8"
    brand: str = "#FF6A3D"
    brand_soft: str = "#FFB199"

    # criticidade: do seguro ao catastrofico
    seguro: str = "#22C55E"
    atencao: str = "#EAB308"
    alerta: str = "#F97316"
    critico: str = "#EF4444"
    emergencia: str = "#7F1D1D"


PALETA = Paleta()

NIVEIS_CRITICIDADE: list[tuple[str, str]] = [
    ("Seguro", PALETA.seguro),
    ("Atencao", PALETA.atencao),
    ("Alerta", PALETA.alerta),
    ("Critico", PALETA.critico),
    ("Emergencia", PALETA.emergencia),
]
COR_POR_NIVEL: dict[str, str] = {nome: cor for nome, cor in NIVEIS_CRITICIDADE}

# usada nos gauges/heatmaps de risco (0-100)
ESCALA_RISCO = [
    (0.0, PALETA.seguro),
    (0.40, PALETA.atencao),
    (0.60, PALETA.alerta),
    (0.80, PALETA.critico),
    (1.0, PALETA.emergencia),
]

# satelites usados pelo INPE
SATELITES = [
    "AQUA_M-T",
    "TERRA_M-M",
    "NOAA-20",
    "NOAA-21",
    "NPP-375",
    "METOP-C",
    "GOES-16",
]
SATELITE_REFERENCIA = "AQUA_M-T"

BIOMAS = ["Amazonia", "Cerrado", "Caatinga", "Pantanal", "Mata Atlantica", "Pampa"]

REGIOES = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]


@dataclass(frozen=True)
class UF:
    sigla: str
    nome: str
    regiao: str
    bioma: str
    lat: float
    lon: float
    peso_fogo: float   # participacao nos focos (calibrado por 2025)
    seca_cat: str      # categoria do Monitor de Secas (nov/2025)
    seca_pct: float    # % do territorio sob seca


# 8 UFs tiveram 100% do territorio em seca em nov/2025: CE, DF, GO, MG, PI, RJ, SP, TO
UFS: list[UF] = [
    UF("AC", "Acre", "Norte", "Amazonia", -9.0, -70.5, 1.2, "S1", 35),
    UF("AM", "Amazonas", "Norte", "Amazonia", -3.4, -65.0, 3.0, "S1", 28),
    UF("AP", "Amapa", "Norte", "Amazonia", 1.4, -51.8, 0.4, "", 5),
    UF("PA", "Para", "Norte", "Amazonia", -4.0, -52.0, 6.5, "S1", 30),
    UF("RO", "Rondonia", "Norte", "Amazonia", -10.9, -62.8, 2.6, "S1", 22),
    UF("RR", "Roraima", "Norte", "Amazonia", 2.0, -61.4, 1.5, "S2", 40),
    UF("TO", "Tocantins", "Norte", "Cerrado", -10.2, -48.3, 7.8, "S3", 100),
    UF("MA", "Maranhao", "Nordeste", "Cerrado", -5.0, -45.3, 8.2, "S2", 70),
    UF("PI", "Piaui", "Nordeste", "Caatinga", -7.7, -42.7, 7.0, "S3", 100),
    UF("CE", "Ceara", "Nordeste", "Caatinga", -5.2, -39.6, 4.4, "S3", 100),
    UF("RN", "Rio Grande do Norte", "Nordeste", "Caatinga", -5.8, -36.6, 2.1, "S2", 65),
    UF("PB", "Paraiba", "Nordeste", "Caatinga", -7.2, -36.5, 2.0, "S2", 60),
    UF("PE", "Pernambuco", "Nordeste", "Caatinga", -8.4, -37.9, 2.8, "S2", 58),
    UF("AL", "Alagoas", "Nordeste", "Mata Atlantica", -9.6, -36.6, 1.0, "S1", 30),
    UF("SE", "Sergipe", "Nordeste", "Caatinga", -10.6, -37.4, 0.9, "S1", 28),
    UF("BA", "Bahia", "Nordeste", "Caatinga", -12.5, -41.7, 6.8, "S2", 75),
    UF("MT", "Mato Grosso", "Centro-Oeste", "Cerrado", -12.6, -55.5, 9.5, "S2", 55),
    UF("MS", "Mato Grosso do Sul", "Centro-Oeste", "Pantanal", -20.5, -54.5, 2.2, "S1", 40),
    UF("GO", "Goias", "Centro-Oeste", "Cerrado", -16.0, -49.5, 5.5, "S3", 100),
    UF("DF", "Distrito Federal", "Centro-Oeste", "Cerrado", -15.8, -47.8, 0.8, "S3", 100),
    UF("MG", "Minas Gerais", "Sudeste", "Cerrado", -18.5, -44.5, 5.2, "S3", 100),
    UF("SP", "Sao Paulo", "Sudeste", "Mata Atlantica", -22.2, -48.6, 3.6, "S2", 100),
    UF("RJ", "Rio de Janeiro", "Sudeste", "Mata Atlantica", -22.3, -42.8, 1.3, "S2", 100),
    UF("ES", "Espirito Santo", "Sudeste", "Mata Atlantica", -19.6, -40.3, 0.9, "S1", 45),
    UF("PR", "Parana", "Sul", "Mata Atlantica", -24.5, -51.5, 1.6, "S1", 25),
    UF("SC", "Santa Catarina", "Sul", "Mata Atlantica", -27.2, -50.5, 1.0, "S0", 15),
    UF("RS", "Rio Grande do Sul", "Sul", "Pampa", -30.0, -53.2, 1.4, "S0", 12),
]

UF_POR_SIGLA: dict[str, UF] = {uf.sigla: uf for uf in UFS}
SIGLAS = [uf.sigla for uf in UFS]


# Faixas do IQAr (CONAMA 506/2024)
@dataclass(frozen=True)
class FaixaIQAr:
    nome: str
    limite: int
    cor: str
    nivel: str


FAIXAS_IQAR: list[FaixaIQAr] = [
    FaixaIQAr("Boa", 40, PALETA.seguro, "Seguro"),
    FaixaIQAr("Moderada", 80, PALETA.atencao, "Atencao"),
    FaixaIQAr("Ruim", 120, PALETA.alerta, "Alerta"),
    FaixaIQAr("Muito Ruim", 200, PALETA.critico, "Critico"),
    FaixaIQAr("Pessima", 400, PALETA.emergencia, "Emergencia"),
]


def classificar_iqar(indice: float) -> FaixaIQAr:
    for faixa in FAIXAS_IQAR:
        if indice <= faixa.limite:
            return faixa
    return FAIXAS_IQAR[-1]


# Categorias do Monitor de Secas (ANA)
SECA_LABEL: dict[str, str] = {
    "": "Sem seca",
    "S0": "Seca fraca",
    "S1": "Seca moderada",
    "S2": "Seca grave",
    "S3": "Seca extrema",
    "S4": "Seca excepcional",
}
SECA_NIVEL: dict[str, str] = {
    "": "Seguro",
    "S0": "Atencao",
    "S1": "Atencao",
    "S2": "Alerta",
    "S3": "Critico",
    "S4": "Emergencia",
}


@dataclass
class Limiares:
    risco_fogo_alerta: float = 0.70
    frp_alto: float = 80.0
    dias_sem_chuva_critico: int = 30
    prob_modelo_alerta: float = 0.65
    iqar_alerta: int = 81


LIMIARES = Limiares()

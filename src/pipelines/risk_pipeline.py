"""Pipeline de IA: previsao de risco de incendio + deteccao de anomalias.

Implementa o diferencial de "integracao com modelo de IA" da Global Solution:

1. ``treinar_modelo_risco`` treina um classificador (Gradient Boosting) que
   estima a probabilidade de risco ALTO de incendio a partir de variaveis
   meteorologicas e de atividade de fogo. O conjunto de treino e sintetico,
   porem governado por uma funcao fisica plausivel (estiagem + calor + vento +
   baixa umidade elevam o risco), o que torna o sinal aprendivel e auditavel.

2. ``prever_risco_estados`` aplica o modelo as condicoes atuais de cada UF.

3. ``detectar_anomalias`` sinaliza picos atipicos na serie diaria de focos
   (z-score movel), util para o storytelling e para disparar alertas.

O modulo nao importa Streamlit. Pode ser treinado/avaliado por console
(``python -m src.pipelines.risk_pipeline``), provando que a camada de IA roda
independente da interface.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split

from src.config import COR_POR_NIVEL, RANDOM_SEED

# Ordem canonica das features (treino e inferencia devem usar a mesma ordem).
FEATURES = ["temperatura", "umidade", "vento_kmh", "dias_sem_chuva",
            "precip_7d", "frp_medio"]


@dataclass
class ModeloRisco:
    """Pacote do modelo treinado + metricas de avaliacao."""
    modelo: GradientBoostingClassifier
    acuracia: float
    auc: float
    importancias: dict[str, float]
    n_treino: int


def _gerar_dataset(n: int, seed: int) -> tuple[pd.DataFrame, np.ndarray]:
    """Gera amostras sinteticas governadas por uma funcao de risco plausivel."""
    rng = np.random.default_rng(seed)
    temperatura = rng.normal(31, 4, n).clip(18, 46)
    umidade = rng.normal(45, 18, n).clip(8, 98)
    vento = rng.normal(13, 6, n).clip(0, 50)
    dias_sem_chuva = rng.poisson(16, n).clip(0, 90)
    precip_7d = np.where(dias_sem_chuva > 7, 0.0, rng.exponential(6, n)).clip(0, 60)
    frp_medio = rng.gamma(2.0, 25, n).clip(0, 400)

    # Score latente: combina os fatores fisicos do risco de fogo.
    # Coeficientes calibrados para um sinal forte (porem ainda probabilistico).
    z = (
        0.14 * (temperatura - 30)
        - 0.12 * (umidade - 45)
        + 0.09 * (vento - 12)
        + 0.18 * (dias_sem_chuva - 16)
        - 0.06 * precip_7d
        + 0.015 * (frp_medio - 50)
    )
    prob = 1 / (1 + np.exp(-z))
    y = (rng.uniform(0, 1, n) < prob).astype(int)  # rotulo com ruido realista

    X = pd.DataFrame({
        "temperatura": temperatura.round(1),
        "umidade": umidade.round(1),
        "vento_kmh": vento.round(1),
        "dias_sem_chuva": dias_sem_chuva,
        "precip_7d": precip_7d.round(1),
        "frp_medio": frp_medio.round(1),
    })
    return X, y


def treinar_modelo_risco(n: int = 4500, seed: int = RANDOM_SEED) -> ModeloRisco:
    """Treina e avalia o classificador de risco de incendio.

    Returns:
        ``ModeloRisco`` com o estimador ajustado e metricas no conjunto de teste.
    """
    X, y = _gerar_dataset(n, seed)
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.25, random_state=seed, stratify=y)

    modelo = GradientBoostingClassifier(
        n_estimators=150, max_depth=3, learning_rate=0.08, random_state=seed)
    modelo.fit(X_tr, y_tr)

    proba = modelo.predict_proba(X_te)[:, 1]
    pred = (proba >= 0.5).astype(int)
    importancias = dict(zip(FEATURES, modelo.feature_importances_.round(3)))

    return ModeloRisco(
        modelo=modelo,
        acuracia=round(float(accuracy_score(y_te, pred)), 3),
        auc=round(float(roc_auc_score(y_te, proba)), 3),
        importancias=importancias,
        n_treino=len(X_tr),
    )


def classificar_nivel(prob: float) -> str:
    """Traduz a probabilidade do modelo (0-1) em nivel de criticidade."""
    if prob < 0.40:
        return "Seguro"
    if prob < 0.60:
        return "Atencao"
    if prob < 0.75:
        return "Alerta"
    if prob < 0.88:
        return "Critico"
    return "Emergencia"


def prever_risco_estados(
    bundle: ModeloRisco, meteo: pd.DataFrame, fogo_uf: pd.DataFrame
) -> pd.DataFrame:
    """Aplica o modelo as condicoes atuais de cada UF.

    Args:
        bundle: modelo treinado.
        meteo: saida do ``weather_provider`` (uma linha por UF).
        fogo_uf: focos agregados por UF (``fire_pipeline.agregar_por_estado``).

    Returns:
        DataFrame por UF com ``prob_incendio``, ``nivel`` e ``cor``.
    """
    base = meteo.merge(
        fogo_uf[["uf", "frp_medio", "focos"]] if not fogo_uf.empty
        else pd.DataFrame(columns=["uf", "frp_medio", "focos"]),
        on="uf", how="left",
    )
    base["frp_medio"] = base["frp_medio"].fillna(0.0)
    base["focos"] = base["focos"].fillna(0).astype(int)

    X = base[FEATURES]
    base["prob_incendio"] = bundle.modelo.predict_proba(X)[:, 1].round(3)
    base["nivel"] = base["prob_incendio"].apply(classificar_nivel)
    base["cor"] = base["nivel"].map(COR_POR_NIVEL)
    return base.sort_values("prob_incendio", ascending=False).reset_index(drop=True)


def detectar_anomalias(serie: pd.DataFrame, z_limite: float = 2.0,
                       janela: int = 14) -> pd.DataFrame:
    """Marca dias com numero de focos atipico (z-score movel).

    Args:
        serie: saida de ``fire_pipeline.serie_diaria``.
        z_limite: quantos desvios-padrao para considerar anomalia.
        janela: tamanho da janela movel.

    Returns:
        A serie com colunas ``zscore`` e ``anomalia`` (bool).
    """
    out = serie.copy()
    if out.empty:
        out["zscore"] = []
        out["anomalia"] = []
        return out
    media = out["focos"].rolling(janela, min_periods=3).mean()
    desvio = out["focos"].rolling(janela, min_periods=3).std().replace(0, np.nan)
    out["zscore"] = ((out["focos"] - media) / desvio).fillna(0).round(2)
    out["anomalia"] = out["zscore"] >= z_limite
    return out


if __name__ == "__main__":
    bundle = treinar_modelo_risco()
    print("=== Modelo de risco de incendio (Gradient Boosting) ===")
    print(f"Amostras de treino : {bundle.n_treino}")
    print(f"Acuracia (teste)   : {bundle.acuracia}")
    print(f"ROC AUC  (teste)   : {bundle.auc}")
    print("Importancia das features:")
    for f, imp in sorted(bundle.importancias.items(), key=lambda x: -x[1]):
        print(f"  {f:<16} {imp}")

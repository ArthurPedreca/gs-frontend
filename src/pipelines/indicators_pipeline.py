"""Indicadores nacionais e geracao de insights (alertas sugeridos).

Cruza as quatro fontes (focos, seca, ar, risco previsto) para produzir:

- ``indicadores_nacionais``: KPIs de alto nivel para o panorama.
- ``gerar_alertas``: a lista de RECOMENDACOES geradas pelo sistema. Cada item e
  um "insight" que sera submetido ao operador humano (human-in-the-loop) na Sala
  de Alertas, onde sera aprovado, ajustado ou recusado.

Manter a geracao de alertas aqui (e nao na UI) garante que a regra de decisao e
testavel e independente do framework de interface.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import LIMIARES, SECA_LABEL


def indicadores_nacionais(focos: pd.DataFrame, seca: pd.DataFrame,
                          ar: pd.DataFrame, risco: pd.DataFrame) -> dict:
    """Consolida indicadores de alto nivel cruzando as fontes."""
    seca_atual = seca[seca["data"] == seca["data"].max()] if not seca.empty else seca
    return {
        "focos_total": int(len(focos)),
        "focos_criticos": int((focos["risco_fogo"] >= LIMIARES.risco_fogo_alerta).sum())
        if not focos.empty else 0,
        "ufs_seca_extrema": int((seca_atual["categoria"].isin(["S3", "S4"])).sum())
        if not seca_atual.empty else 0,
        "ufs_seca_total": int((seca_atual["pct_territorio"] >= 99).sum())
        if not seca_atual.empty else 0,
        "cidades_ar_ruim": int((ar["iqar"] >= LIMIARES.iqar_alerta).sum())
        if not ar.empty else 0,
        "uf_maior_risco": risco.iloc[0]["estado"] if not risco.empty else "-",
        "prob_maior_risco": float(risco.iloc[0]["prob_incendio"]) if not risco.empty else 0.0,
    }


def _novo_alerta(tipo, severidade, titulo, local, descricao, recomendacao, fonte, score):
    return {
        "id": f"{tipo[:3].upper()}-{abs(hash((tipo, local))) % 10000:04d}",
        "tipo": tipo,
        "severidade": severidade,   # nivel de criticidade (cor semantica)
        "titulo": titulo,
        "local": local,
        "descricao": descricao,
        "recomendacao": recomendacao,
        "fonte": fonte,
        "score": round(float(score), 3),  # usado para ordenar por prioridade
    }


def gerar_alertas(focos_uf: pd.DataFrame, risco: pd.DataFrame,
                  ar: pd.DataFrame, seca: pd.DataFrame,
                  anomalias: pd.DataFrame | None = None) -> list[dict]:
    """Gera a fila de alertas sugeridos a partir do estado atual dos dados."""
    alertas: list[dict] = []

    # 1) Risco de incendio previsto pelo modelo (UFs criticas/emergencia).
    if not risco.empty:
        for _, r in risco[risco["nivel"].isin(["Critico", "Emergencia"])].head(4).iterrows():
            evac = r["nivel"] == "Emergencia"
            alertas.append(_novo_alerta(
                tipo="Incendio",
                severidade=r["nivel"],
                titulo=("Evacuacao preventiva sugerida" if evac
                        else "Despacho de brigada sugerido"),
                local=f"{r['estado']} ({r['uf']})",
                descricao=(f"Modelo estima {r['prob_incendio']*100:.0f}% de risco de "
                           f"incendio. Umidade {r['umidade']:.0f}%, "
                           f"{int(r['dias_sem_chuva'])} dias sem chuva, "
                           f"vento {r['vento_kmh']:.0f} km/h."),
                recomendacao=("Acionar Defesa Civil e preparar rota de evacuacao."
                              if evac else
                              "Posicionar brigada de incendio e veiculos de combate."),
                fonte="Modelo IA + Meteorologia",
                score=r["prob_incendio"],
            ))

    # 2) Focos concentrados (mais focos criticos observados por UF).
    if not focos_uf.empty:
        for _, r in focos_uf.sort_values("criticos", ascending=False).head(2).iterrows():
            if r["criticos"] <= 0:
                continue
            alertas.append(_novo_alerta(
                tipo="Foco",
                severidade="Alerta",
                titulo="Concentracao de focos criticos",
                local=f"{r['estado']} ({r['uf']})",
                descricao=(f"{int(r['criticos'])} focos com risco >= "
                           f"{LIMIARES.risco_fogo_alerta:.0%} no recorte atual "
                           f"(FRP medio {r['frp_medio']:.0f} MW)."),
                recomendacao="Sobrevoo de reconhecimento e aviso aos municipios.",
                fonte="INPE / BDQueimadas",
                score=min(1.0, r["criticos"] / max(1, focos_uf["criticos"].max())),
            ))

    # 3) Qualidade do ar (cidades acima do limiar de alerta).
    if not ar.empty:
        for _, r in ar[ar["iqar"] >= LIMIARES.iqar_alerta].head(3).iterrows():
            alertas.append(_novo_alerta(
                tipo="Ar",
                severidade=r["nivel"],
                titulo=f"Qualidade do ar {r['categoria'].lower()}",
                local=f"{r['cidade']} ({r['uf']})",
                descricao=(f"IQAr {r['iqar']} ({r['categoria']}), "
                           f"MP2.5 {r['pm25']} ug/m3 - poluente {r['poluente']}."),
                recomendacao=("Emitir aviso a populacao de risco e suspender "
                              "atividades ao ar livre em escolas."),
                fonte="IQAr / CONAMA 506-2024",
                score=min(1.0, r["iqar"] / 300),
            ))

    # 4) Seca extrema (gestao hidrica).
    if not seca.empty:
        atual = seca[seca["data"] == seca["data"].max()]
        for _, r in atual[atual["categoria"].isin(["S3", "S4"])].head(3).iterrows():
            alertas.append(_novo_alerta(
                tipo="Seca",
                severidade="Critico" if r["categoria"] == "S3" else "Emergencia",
                titulo=f"{SECA_LABEL[r['categoria']]} em curso",
                local=f"{r['estado']} ({r['uf']})",
                descricao=(f"{r['pct_territorio']:.0f}% do territorio sob "
                           f"{SECA_LABEL[r['categoria']].lower()}."),
                recomendacao="Avaliar plano de contingencia hidrica e racionamento.",
                fonte="Monitor de Secas / ANA",
                score=r["pct_territorio"] / 100,
            ))

    # 5) Anomalia temporal (pico atipico de focos).
    if anomalias is not None and not anomalias.empty and bool(anomalias["anomalia"].any()):
        pico = anomalias[anomalias["anomalia"]].sort_values("zscore").iloc[-1]
        alertas.append(_novo_alerta(
            tipo="Anomalia",
            severidade="Alerta",
            titulo="Pico anomalo de focos detectado",
            local="Nacional",
            descricao=(f"Dia {pico['data'].date()} com {int(pico['focos'])} focos "
                       f"(z-score {pico['zscore']:.1f}) acima do padrao recente."),
            recomendacao="Investigar causa (frente seca, evento de fogo de grande porte).",
            fonte="Deteccao de anomalias (IA)",
            score=min(1.0, float(pico["zscore"]) / 4),
        ))

    # Prioriza por severidade e depois por score.
    ordem = {"Emergencia": 0, "Critico": 1, "Alerta": 2, "Atencao": 3, "Seguro": 4}
    alertas.sort(key=lambda a: (ordem.get(a["severidade"], 9), -a["score"]))
    return alertas


if __name__ == "__main__":
    from src.providers import get_focos, get_seca, get_qualidade_ar, get_meteorologia
    from src.pipelines.fire_pipeline import agregar_por_estado, serie_diaria
    from src.pipelines.risk_pipeline import (
        treinar_modelo_risco, prever_risco_estados, detectar_anomalias)

    focos = get_focos()
    seca = get_seca()
    ar = get_qualidade_ar()
    meteo = get_meteorologia()
    fogo_uf = agregar_por_estado(focos)
    risco = prever_risco_estados(treinar_modelo_risco(), meteo, fogo_uf)
    anom = detectar_anomalias(serie_diaria(focos))

    print("Indicadores nacionais:", indicadores_nacionais(focos, seca, ar, risco))
    alertas = gerar_alertas(fogo_uf, risco, ar, seca, anom)
    print(f"\n{len(alertas)} alertas sugeridos (top 5):")
    for a in alertas[:5]:
        print(f"  [{a['severidade']:<10}] {a['titulo']} - {a['local']}")

"""Tela 5 - Sala de Alertas (Human-in-the-loop).

Fecha o storytelling na ACAO. O sistema gera recomendacoes (insights) a partir
do cruzamento das fontes e do modelo de IA; cada recomendacao precisa ser
validada por um operador humano antes de virar uma ordem operacional:

    Aprovar  -> emite o alerta como sugerido
    Ajustar  -> aprova com severidade revisada e justificativa
    Recusar  -> descarta com justificativa

As decisoes sao persistidas no ``session_state`` (camada ``state``) e sobrevivem
ao ciclo de rerun. Este e o componente de feedback humano exigido no enunciado.
"""

from __future__ import annotations

import streamlit as st

from src.config import NIVEIS_CRITICIDADE
from src.pipelines.indicators_pipeline import gerar_alertas
from src.state.session import get_decisao, registrar_decisao, resumo_decisoes
from src.ui.components import badge, cabecalho_secao, legenda_criticidade, linha_kpis

_NIVEIS = [n for n, _ in NIVEIS_CRITICIDADE]


def render(ctx: dict) -> None:
    cabecalho_secao(
        "Sala de Alertas",
        "Insights gerados pelo sistema aguardando validacao humana antes de virarem "
        "acao operacional.",
    )

    alertas = gerar_alertas(ctx["fogo_uf"], ctx["risco"], ctx["ar"],
                            ctx["seca"], ctx["serie"])
    resumo = resumo_decisoes()
    pendentes = sum(1 for a in alertas if get_decisao(a["id"]) is None)

    linha_kpis([
        {"label": "Sugeridos", "valor": str(len(alertas)), "ajuda": "Insights na fila"},
        {"label": "Pendentes", "valor": str(pendentes), "nivel": "Alerta",
         "ajuda": "Aguardando decisao"},
        {"label": "Aprovados", "valor": str(resumo["Aprovado"]), "nivel": "Seguro"},
        {"label": "Ajustados", "valor": str(resumo["Ajustado"]), "nivel": "Atencao"},
        {"label": "Recusados", "valor": str(resumo["Recusado"]), "nivel": "Critico"},
    ])

    legenda_criticidade("Severidade sugerida")
    st.caption("As decisoes ficam salvas durante a sessao (resistem ao rerun).")

    if not alertas:
        st.success("Nenhum alerta no recorte atual. Situacao sob controle. ✅", icon="✅")
        return

    for a in alertas:
        _render_card(a)

    _historico(alertas)


def _render_card(a: dict) -> None:
    """Renderiza um cartao de alerta com o fluxo de decisao humana."""
    with st.container(border=True):
        info, acao = st.columns([2.3, 1])

        with info:
            st.markdown(
                f"{badge(a['severidade'], a['severidade'])} "
                f"&nbsp;**{a['titulo']}** &nbsp;·&nbsp; "
                f"<span style='opacity:.7'>{a['local']}</span> "
                f"<span style='opacity:.5'>#{a['id']}</span>",
                unsafe_allow_html=True)
            st.markdown(a["descricao"])
            st.markdown(f"➡️ **Recomendacao:** {a['recomendacao']}")
            st.caption(f"Tipo: {a['tipo']} · Fonte: {a['fonte']} · "
                       f"Prioridade: {a['score']:.2f}")

        with acao:
            decisao_atual = get_decisao(a["id"])
            if decisao_atual:
                _mostrar_decisao(a, decisao_atual)
            else:
                _form_decisao(a)


def _form_decisao(a: dict) -> None:
    """Formulario de decisao (aparece enquanto o alerta esta pendente)."""
    aid = a["id"]
    decisao = st.radio("Decisao", ["Aprovar", "Ajustar", "Recusar"],
                       key=f"dec_{aid}", horizontal=False)

    severidade_final = a["severidade"]
    if decisao == "Ajustar":
        severidade_final = st.selectbox(
            "Severidade revisada", _NIVEIS,
            index=_NIVEIS.index(a["severidade"]), key=f"sev_{aid}")

    justificativa = st.text_input("Justificativa (opcional)", key=f"just_{aid}",
                                  placeholder="ex.: confirmado por brigada local")

    if st.button("Confirmar", key=f"btn_{aid}", width="stretch", type="primary"):
        mapa = {"Aprovar": "Aprovado", "Ajustar": "Ajustado", "Recusar": "Recusado"}
        registrar_decisao(aid, mapa[decisao], justificativa,
                          severidade_final if decisao != "Recusar" else None)
        st.rerun()


def _mostrar_decisao(a: dict, d: dict) -> None:
    """Mostra o status apos a decisao + opcao de reabrir."""
    txt = f"**{d['decisao']}** · {d['quando']}"
    if d["decisao"] == "Aprovado":
        st.success(txt + (f"\n\nAlerta emitido como **{d['severidade_final']}**."
                          if d["severidade_final"] else ""), icon="✅")
    elif d["decisao"] == "Ajustado":
        st.warning(txt + f"\n\nSeveridade revisada para **{d['severidade_final']}**.",
                   icon="✏️")
    else:
        st.error(txt + "\n\nAlerta descartado.", icon="🚫")

    if d["justificativa"]:
        st.caption(f"📝 {d['justificativa']}")

    if st.button("Reabrir", key=f"reab_{a['id']}", width="stretch"):
        st.session_state["decisoes_alertas"].pop(a["id"], None)
        st.rerun()


def _historico(alertas: list[dict]) -> None:
    """Log das decisoes tomadas na sessao."""
    decididos = [(a, get_decisao(a["id"])) for a in alertas if get_decisao(a["id"])]
    with st.expander(f"📜 Historico de decisoes ({len(decididos)})"):
        if not decididos:
            st.caption("Nenhuma decisao registrada ainda.")
            return
        for a, d in decididos:
            st.markdown(
                f"- `{d['quando']}` **{d['decisao']}** · {a['titulo']} "
                f"({a['local']}) — {d['justificativa'] or 'sem justificativa'}")

"""Camada de orquestracao e transformacao de dados (pipelines).

Recebe os dados brutos dos ``providers`` e aplica limpeza, filtros, agregacao,
enriquecimento e o modelo de IA. Nao conhece Streamlit: pode ser executada e
testada por console, provando que a arquitetura nao depende da interface.

    fire_pipeline       -> filtros + agregacoes dos focos de calor
    risk_pipeline       -> modelo de IA (risco de fogo) + deteccao de anomalias
    indicators_pipeline -> indicadores nacionais cruzando as fontes

Os submodulos sao importados diretamente (ex.: ``from src.pipelines.fire_pipeline
import aplicar_filtros``) - por isso este ``__init__`` nao faz imports ansiosos,
o que tambem permite ``python -m src.pipelines.<modulo>`` sem avisos do runpy.
"""

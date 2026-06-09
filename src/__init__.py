"""BRASA - Brasil Resiliente: Alerta e Situacao Ambiental.

Pacote raiz da aplicacao. A arquitetura segue as camadas exigidas na disciplina:

    providers/  -> acesso a dados externos (focos, seca, ar, clima)
    pipelines/  -> orquestracao, limpeza, agregacao e enriquecimento (+ modelo de IA)
    features/   -> telas / responsabilidades da interface
    state/      -> gerenciamento centralizado de estado (st.session_state)
    ui/         -> componentes visuais reutilizaveis e composicao de layout

O ponto de entrada e o ``app.py`` na raiz do repositorio.
"""

__version__ = "1.0.0"
__app_name__ = "BRASA"

"""Camada de features: cada modulo e uma tela/responsabilidade da interface.

Ordem das telas segue o storytelling "do panorama ao detalhe a acao":
    overview     -> panorama nacional (visao geral)
    fire_monitor -> mapa de focos (detalhe geografico)
    analytics    -> tendencias e comparativos
    risk_ai      -> risco preditivo (modelo de IA)
    alerts       -> sala de alertas (human-in-the-loop)
"""

from . import alerts, analytics, fire_monitor, overview, risk_ai

__all__ = ["overview", "fire_monitor", "analytics", "risk_ai", "alerts"]

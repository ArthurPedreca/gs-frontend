"""Camada de acesso a dados externos (providers).

Cada provider isola a "fonte" do resto do sistema: ele entrega um ``DataFrame``
bruto com o mesmo schema que a fonte real entregaria, sem qualquer regra de
negocio. A transformacao fica na camada ``pipelines/``.

Fontes replicadas (dados simulados, porem com schema e estatisticas reais):
    - fire_provider          -> INPE / BDQueimadas (focos de calor)
    - drought_provider       -> Monitor de Secas / ANA (categorias S0-S4)
    - air_quality_provider   -> IQAr (CONAMA 506/2024)
    - weather_provider       -> variaveis meteorologicas por UF
"""

from .fire_provider import get_focos
from .drought_provider import get_seca
from .air_quality_provider import get_qualidade_ar
from .weather_provider import get_meteorologia

__all__ = ["get_focos", "get_seca", "get_qualidade_ar", "get_meteorologia"]

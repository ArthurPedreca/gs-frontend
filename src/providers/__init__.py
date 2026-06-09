"""Leitura dos dados (focos, seca, ar e meteorologia)."""

from .fire_provider import get_focos
from .drought_provider import get_seca
from .air_quality_provider import get_qualidade_ar
from .weather_provider import get_meteorologia

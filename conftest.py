"""Configuracao de testes: garante que ``import src`` funcione a partir da raiz."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

"""Legendas automáticas em português de Portugal."""

__version__ = "0.1.0"

from .ptpt import adaptar  # noqa: E402
from .segmentar import Legenda, Palavra, Regras, segmentar  # noqa: E402

__all__ = ["adaptar", "segmentar", "Legenda", "Palavra", "Regras", "__version__"]

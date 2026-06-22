"""Effective-medium material models."""

from dispersion.material import Bruggeman
from dispersion.material import EffectiveMedium
from dispersion.material import MaxwellGarnett
from dispersion.material import Simple

__all__ = ["EffectiveMedium", "Simple", "MaxwellGarnett", "Bruggeman"]

try:
    from dispersion._version import __version__
except ImportError:
    __version__ = "0+unknown"

from dispersion.spectrum import Spectrum, SpectrumType, SpectrumUnit
from dispersion.properties import OpticalProperty, OpticalPropertyChannel
from dispersion.datasets import *
from dispersion.models import *
from dispersion.spectral_data import *
from dispersion.io import Writer, Reader
from dispersion.material import Material
from dispersion.effective_medium import EffectiveMedium, Simple, MaxwellGarnett, Bruggeman
from dispersion.catalogue import Catalogue, rebuild_catalogue
from dispersion.config import get_config, default_config

__all__ = ["__version__", "Spectrum", "SpectrumType", "SpectrumUnit",
            "Material", "Catalogue", "get_config",
            "OpticalProperty", "OpticalPropertyChannel",
            "Constant", "Interpolation", "Extrapolation",
            "Sellmeier", "Sellmeier2", "Polynomial",
            "RefractiveIndexInfo", "Cauchy", "Gases",
            "Herzberger", "Retro", "Exotic", "Drude",
            "DrudeLorentz", "TaucLorentz", "Fano",
            "EffectiveMedium", "Simple",
            "MaxwellGarnett", "Bruggeman", "rebuild_catalogue",
            "Writer", "Reader"]

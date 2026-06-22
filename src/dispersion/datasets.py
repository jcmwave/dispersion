"""Spectral datasets used to evaluate optical properties."""

from dispersion.spectral_data import Constant
from dispersion.spectral_data import Extrapolation
from dispersion.spectral_data import Interpolation
from dispersion.spectral_data import SpectralData

Dataset = SpectralData
ConstantDataset = Constant
TabulatedDataset = Interpolation
ExtrapolatedDataset = Extrapolation

__all__ = [
    "Dataset",
    "SpectralData",
    "Constant",
    "ConstantDataset",
    "Interpolation",
    "TabulatedDataset",
    "Extrapolation",
    "ExtrapolatedDataset",
]

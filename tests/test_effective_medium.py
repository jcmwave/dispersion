import numpy as np
import pytest

from dispersion import Bruggeman, Material, MaxwellGarnett, Simple, Spectrum
from dispersion import SpectrumType, SpectrumUnit
from dispersion import effective_medium


@pytest.fixture
def spectrum():
    return Spectrum([500.0, 600.0], unit="nanometer")


@pytest.fixture
def materials():
    return Material(fixed_n=1.0), Material(fixed_n=2.0)


def test_effective_medium_module_reexports_material_classes():
    assert effective_medium.Simple is Simple
    assert effective_medium.MaxwellGarnett is MaxwellGarnett
    assert effective_medium.Bruggeman is Bruggeman


def test_simple_effective_medium_linearly_mixes_permittivity(spectrum, materials):
    base, inclusion = materials
    medium = Simple(spectrum, base, inclusion, filling_fraction=0.25)

    eps = medium.get_permittivity(Spectrum(550e-9))

    assert np.isclose(eps, 1.75 + 0.0j)


def test_effective_medium_does_not_mutate_input_spectrum(spectrum, materials):
    base, inclusion = materials

    Simple(spectrum, base, inclusion, filling_fraction=0.25)

    assert spectrum.unit is SpectrumUnit.NANOMETER
    assert spectrum.spectrum_type is SpectrumType.WAVELENGTH
    assert np.allclose(spectrum.values, [500.0, 600.0])


def test_maxwell_garnett_returns_base_material_for_zero_fraction(
    spectrum,
    materials,
):
    base, inclusion = materials
    medium = MaxwellGarnett(spectrum, base, inclusion, filling_fraction=0.0)

    assert np.isclose(medium.get_permittivity(Spectrum(550e-9)), 1.0 + 0.0j)


def test_maxwell_garnett_matches_formula(spectrum, materials):
    base, inclusion = materials
    medium = MaxwellGarnett(spectrum, base, inclusion, filling_fraction=0.25)
    eps_base = 1.0
    eps_inclusion = 4.0
    expected = eps_base * (
        2 * (1 - 0.25) * eps_base + (1 + 2 * 0.25) * eps_inclusion
    ) / ((2 + 0.25) * eps_base + (1 - 0.25) * eps_inclusion)

    assert np.isclose(medium.get_permittivity(Spectrum(550e-9)), expected)


def test_bruggeman_keeps_base_material_for_zero_fraction(spectrum, materials):
    base, inclusion = materials
    medium = Bruggeman(spectrum, base, inclusion, filling_fraction=0.0)

    eps = medium.get_permittivity(Spectrum(550e-9))


    assert np.isclose(eps, 1.0 + 0.0j)


def test_effective_medium_rejects_invalid_filling_fraction(spectrum, materials):
    base, inclusion = materials

    with pytest.raises(ValueError, match="filling fraction"):
        Simple(spectrum, base, inclusion, filling_fraction=1.5)

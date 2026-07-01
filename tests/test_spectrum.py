import pytest
import numpy as np
from dispersion import Spectrum, SpectrumType, SpectrumUnit
from dispersion.spectrum import safe_inverse

def test_scalar_init():
    spectrum = Spectrum(1.3)
    assert spectrum.values == 1.3


def test_integer_scalar_init():
    spectrum = Spectrum(500, unit='nanometer')
    assert np.isclose(spectrum.standard_rep, 500e-9)
    assert spectrum.spectrum_type is SpectrumType.WAVELENGTH
    assert spectrum.unit is SpectrumUnit.NANOMETER

def test_list_init():
    spectrum = Spectrum([0.5, 1.0])

def test_safe_inverse():
    values = np.array([0.0, 2.0, np.inf])
    inverse = safe_inverse(values)
    assert inverse[0] == np.inf
    assert inverse[1] == 0.5
    assert inverse[2] == 0.0

def test_standardise():
    spectrum = Spectrum([0.5, 1.0])
    assert spectrum.standard_rep[0] == 0.5
    assert spectrum.standard_rep[1] == 1.0

def test_from_wavelength():
    spectrum1 = Spectrum([500, 800],
                         spectrum_type = 'wavelength',
                         unit='nanometer')
    np.testing.assert_allclose(spectrum1.standard_rep, [5.e-7, 8.e-7])

    spectrum2 = Spectrum([0.5, 0.8],
                         spectrum_type = 'wavelength',
                         unit='micrometre')
    np.testing.assert_allclose(spectrum2.standard_rep, [5.e-7, 8.e-7])

    spectrum3 = Spectrum([5., 8.],
                         spectrum_type = 'wavelength',
                         unit='centimetre')
    np.testing.assert_allclose(spectrum3.standard_rep, [5.e-2, 8.e-2])


def test_unit_aliases_normalise_to_enums():
    aliases = {
        SpectrumUnit.METER: ["meter", "metre", "m"],
        SpectrumUnit.CENTIMETER: ["centimeter", "centimetre", "cm"],
        SpectrumUnit.MICROMETER: ["micrometer", "micrometre", "um", "μm"],
        SpectrumUnit.NANOMETER: ["nanometer", "nanometre", "nm"],
        SpectrumUnit.ANGSTROM: ["a", "angstrom", "Å"],
    }

    for unit, unit_aliases in aliases.items():
        for alias in unit_aliases:
            assert Spectrum(1.0, unit=alias).unit is unit

    assert Spectrum(1.0, spectrum_type="frequency", unit="hertz").unit is SpectrumUnit.HERTZ
    assert Spectrum(1.0, spectrum_type="energy", unit="electronvolt").unit is SpectrumUnit.ELECTRONVOLT
    assert Spectrum(1.0, spectrum_type="angularfrequency", unit="rad/s").unit is SpectrumUnit.PER_SECOND
    assert Spectrum(1.0, spectrum_type="wavenumber", unit="1/cm").unit is SpectrumUnit.INVERSE_CENTIMETER


def test_enum_inputs_are_accepted():
    spectrum = Spectrum(
        500,
        spectrum_type=SpectrumType.WAVELENGTH,
        unit=SpectrumUnit.NANOMETER,
    )

    assert spectrum.spectrum_type is SpectrumType.WAVELENGTH
    assert spectrum.unit is SpectrumUnit.NANOMETER
    assert np.isclose(spectrum.convert_to(SpectrumType.ENERGY, SpectrumUnit.ELECTRONVOLT),
                      2.479683968664005)


def test_display_labels_default_to_typographic_with_ascii_option():
    spectrum = Spectrum(0.5, unit="um")

    assert Spectrum.display_string("um") == "μm"
    assert Spectrum.display_string("um", ascii_only=True) == "um"
    assert Spectrum.display_string("angstrom") == "Å"
    assert Spectrum.display_string("angstrom", ascii_only=True) == "angstrom"
    assert spectrum.get_type_unit_string() == "wavelength (μm)"
    assert spectrum.get_type_unit_string(ascii_only=True) == "wavelength (um)"


def test_invalid_unit_type_combination_lists_valid_units():
    with pytest.raises(ValueError, match="valid units for type frequency"):
        Spectrum(500, spectrum_type="frequency", unit="nm")


def test_invalid_unit_lists_aliases():
    with pytest.raises(ValueError, match="valid units and aliases"):
        Spectrum(500, unit="furlong")


def test_to_energy():
    spectrum = Spectrum([1.0, 2.0],
                        spectrum_type='energy',
                        unit='ev')
    np.testing.assert_allclose(spectrum.standard_rep,
                               [1.23984198e-06, 6.19920992e-07])

def test_from_frequency():
    spectrum = Spectrum([1e15, 1e16],
                        spectrum_type='frequency',
                        unit='hz')
    np.testing.assert_allclose(spectrum.standard_rep,
                               [2.99792458e-07, 2.99792458e-08])

def test_from_ang_frequency():
    spectrum = Spectrum([2e15, 3e16],
                        spectrum_type='angularfrequency',
                        unit='1/s')
    np.testing.assert_allclose(spectrum.standard_rep,
                               [9.41825784e-07, 6.27883856e-08])

def test_from_wavenumber():
    spectrum = Spectrum([12500., 25000.],
                        spectrum_type='wavenumber',
                        unit='1/cm')
    np.testing.assert_allclose(spectrum.standard_rep,
                               [5.02654825e-06, 2.51327412e-06])



def test_from_energy():
    spectrum = Spectrum([500, 800],
                         spectrum_type = 'wavelength',
                         unit='nanometer')

    vals = spectrum.convert_to('energy','ev')
    np.testing.assert_allclose(vals, [2.47968397, 1.54980248])

def test_to_frequency():
    spectrum = Spectrum([500, 800],
                         spectrum_type = 'wavelength',
                         unit='nanometer')

    vals = spectrum.convert_to('frequency','hz')
    np.testing.assert_allclose(vals, [5.99584916e14, 3.74740572e14])

def test_to_angfrequency():
    spectrum = Spectrum([500, 800],
                         spectrum_type = 'wavelength',
                         unit='nanometer')

    vals = spectrum.convert_to('angularfrequency','1/s')
    np.testing.assert_allclose(vals, [3.76730313e15, 2.35456446e15])

def test_to_wavenumber():
    spectrum = Spectrum([500, 800],
                         spectrum_type = 'wavelength',
                         unit='nanometer')

    vals = spectrum.convert_to('wavenumber','1/cm')
    np.testing.assert_allclose(vals, [125663.70614359, 78539.81633974])


def test_round_trip_conversions_use_tolerance():
    spectrum = Spectrum([500, 800], unit="nanometer")

    for spectrum_type, unit in [
        (SpectrumType.WAVELENGTH, SpectrumUnit.CENTIMETER),
        (SpectrumType.FREQUENCY, SpectrumUnit.HERTZ),
        (SpectrumType.ANGULAR_FREQUENCY, SpectrumUnit.PER_SECOND),
        (SpectrumType.WAVENUMBER, SpectrumUnit.INVERSE_CENTIMETER),
        (SpectrumType.ENERGY, SpectrumUnit.ELECTRONVOLT),
    ]:
        converted = spectrum.convert_to(spectrum_type, unit)
        round_trip = Spectrum(converted, spectrum_type=spectrum_type, unit=unit)
        np.testing.assert_allclose(round_trip.standard_rep, spectrum.standard_rep)

def test_contains():
    spectrum1 = Spectrum([400., 800.],
                         spectrum_type = 'wavelength',
                         unit='nanometer')

    spectrum2 = Spectrum([500., 700.],
                         spectrum_type = 'wavelength',
                         unit='nanometer')

    assert spectrum1.contains(spectrum2)

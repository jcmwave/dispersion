"""ToDo add unit tests for all models"""
import pytest
import numpy as np
from dispersion import Constant, Interpolation, Extrapolation, Sellmeier, Drude
from dispersion import Spectrum

def test_constant_init():
    spec_data = Constant(1.2)
    spectrum = Spectrum([500e-9])
    assert np.isclose(spec_data.evaluate(spectrum),1.2)

def test_interpolation():
    data = np.array([[500,1.2],
                     [800,1.4]])
    spec_data = Interpolation(data,unit='nanometer')
    spectrum = Spectrum(500e-9)
    assert np.isclose(spec_data.evaluate(spectrum),1.2)
    spectrum = Spectrum(800e-9)
    assert np.isclose(spec_data.evaluate(spectrum),1.4)

def test_interpolation_clips_lower_bound_roundoff():
    data = np.array([[5.000000000000001e-7, 1.2],
                     [6.0e-7, 1.4]])
    spec_data = Interpolation(data, unit='meter')
    spectrum = Spectrum(500e-9)

    assert np.isclose(spec_data.evaluate(spectrum), 1.2)

def test_interpolation_clips_upper_bound_roundoff():
    data = np.array([[5.0e-7, 1.2],
                     [5.999999999999999e-7, 1.4]])
    spec_data = Interpolation(data, unit='meter')
    spectrum = Spectrum(600e-9)

    assert np.isclose(spec_data.evaluate(spectrum), 1.4)

def test_interpolation_still_rejects_out_of_range_values():
    data = np.array([[5.0e-7, 1.2],
                     [6.0e-7, 1.4]])
    spec_data = Interpolation(data, unit='meter')
    spectrum = Spectrum(499e-9)

    with pytest.raises(ValueError, match="evaluation requested"):
        spec_data.evaluate(spectrum)


def test_extrapolation_does_not_mutate_constructor_spectrum():
    data = np.array([[500, 1.2],
                     [800, 1.4]])
    spec_data = Interpolation(data, unit='nanometer')
    extended_spectrum = Spectrum([0.4, 0.9], unit="micrometer")

    Extrapolation(spec_data, extended_spectrum)

    assert extended_spectrum.get_type_unit_string(ascii_only=True) == "wavelength (um)"
    np.testing.assert_allclose(extended_spectrum.values, [0.4, 0.9])


def test_extrapolation_evaluate_does_not_mutate_input_spectrum():
    data = np.array([[500, 1.2],
                     [800, 1.4]])
    spec_data = Interpolation(data, unit='nanometer')
    extrapolation = Extrapolation(spec_data, Spectrum([0.4, 0.9], unit="micrometer"))
    spectrum = Spectrum(0.45, unit="micrometer")

    extrapolation.evaluate(spectrum)

    assert spectrum.get_type_unit_string(ascii_only=True) == "wavelength (um)"
    assert np.isclose(spectrum.values, 0.45)

def test_sellmeier():
    model_parameters = [0, 0.6961663, 0.0684043, 0.4079426,
                      0.1162414, 0.8974794, 9.896161]
    spec_data = Sellmeier(model_parameters,valid_range=[0.21,6.7],
                          unit='um')
    spectrum = Spectrum(0.5876e-6)
    assert np.isclose(spec_data.evaluate(spectrum),1.4585,atol=1e-3)

def test_drude():
    model_parameters = [8.55, 18.4e-3]
    spec_data = Drude(model_parameters,valid_range=[0.0,np.inf],
                          unit='ev',spectrum_type='energy')
    spectrum = Spectrum(0.5876e-6)
    spec_data.evaluate(spectrum)
    #assert np.isclose(spec_data.evaluate(spectrum),1.4585,atol=1e-3)

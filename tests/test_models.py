import numpy as np
import pytest

from dispersion import Spectrum
from dispersion import models
from dispersion.models import Cauchy, Drude, Model, Sellmeier


def test_model_is_abstract():
    with pytest.raises(TypeError):
        Model([1.0], valid_range=[0.0, 1.0])


def test_models_module_reexports_public_model_classes():
    assert models.Model is Model
    assert models.Sellmeier is Sellmeier
    assert models.Cauchy is Cauchy
    assert models.Drude is Drude
    assert "TaucLorentz" in models.__all__
    assert "Fano" in models.__all__


def test_model_registry_resolves_public_models():
    assert models.get_model_class("Cauchy") is Cauchy
    assert models.MODEL_REGISTRY["Drude"] is Drude


def test_model_registry_rejects_unknown_models():
    with pytest.raises(NameError, match="not registered"):
        models.get_model_class("NotAModel")


def test_wavelength_model_requires_expected_unit():
    with pytest.raises(ValueError, match="unit.*must be um, received nm"):
        Cauchy([1.5], valid_range=[0.4, 0.8], unit="nanometer")


def test_cauchy_evaluates_polynomial_in_wavelength():
    model = Cauchy(
        np.array([1.5, 0.01, -2.0]),
        valid_range=[0.4, 0.8],
        unit="um",
    )
    spectrum = Spectrum(0.5, unit="micrometer")

    assert np.isclose(model.evaluate(spectrum), 1.54)


def test_drude_requires_energy_units():
    with pytest.raises(ValueError, match="spectrum_type.*must be energy, received wavelength"):
        Drude([8.55, 18.4e-3], valid_range=[0.0, np.inf], unit="um")


def test_drude_evaluates_complex_permittivity():
    model = Drude(
        [8.55, 18.4e-3],
        valid_range=[0.0, np.inf],
        spectrum_type="energy",
        unit="ev",
    )
    spectrum = Spectrum(2.0, spectrum_type="energy", unit="ev")
    expected = 1.0 - 8.55**2 / (2.0**2 + 1j * 18.4e-3 * 2.0)

    assert np.isclose(model.evaluate(spectrum), expected)


def test_model_dict_repr_contains_output_and_parameters():
    model = Cauchy(
        np.array([1.5, 0.01, -2.0]),
        valid_range=[0.4, 0.8],
        unit="um",
    )
    data = model.dict_repr()

    assert data["DataType"] == "model Cauchy"
    assert data["SpectrumType"] == "wavelength"
    assert data["Unit"] == "um"
    assert data["Yields"] == "n"
    assert np.allclose(
        np.array([float(value) for value in data["Parameters"].split()]),
        [1.5, 0.01, -2.0],
    )

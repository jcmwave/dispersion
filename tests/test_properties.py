import numpy as np
import pytest

from dispersion.properties import (
    OpticalProperty,
    OpticalPropertyChannel,
    convert_optical_property,
    legacy_name_for_property,
    property_from_legacy_name,
)


class FixedEvaluator:
    def __init__(self, value):
        self.value = value

    def evaluate(self, spectrum):
        return self.value


def test_optical_property_from_value_accepts_aliases():
    assert OpticalProperty.from_value("n") == OpticalProperty.REFRACTIVE_INDEX
    assert OpticalProperty.from_value("refractive-index") == OpticalProperty.REFRACTIVE_INDEX
    assert OpticalProperty.from_value("epsilon") == OpticalProperty.PERMITTIVITY
    assert OpticalProperty.from_value("absorption-coefficient") == (
        OpticalProperty.ABSORPTION_COEFFICIENT
    )


def test_optical_property_from_value_rejects_unknown_alias():
    with pytest.raises(ValueError, match="unsupported optical property"):
        OpticalProperty.from_value("conductivity")


def test_optical_property_channel_combines_real_and_imaginary_parts():
    channel = OpticalPropertyChannel(
        OpticalProperty.REFRACTIVE_INDEX,
        real=FixedEvaluator(1.5),
        imag=FixedEvaluator(0.1),
    )

    assert channel.evaluate(None) == 1.5 + 0.1j


def test_optical_property_channel_prefers_complex_evaluator():
    channel = OpticalPropertyChannel(
        OpticalProperty.PERMITTIVITY,
        real=FixedEvaluator(1.0),
        imag=FixedEvaluator(2.0),
        complex=FixedEvaluator(3.0 + 4.0j),
    )

    assert channel.evaluate(None) == 3.0 + 4.0j


def test_optical_property_channel_rejects_incomplete_channel():
    channel = OpticalPropertyChannel(
        OpticalProperty.REFRACTIVE_INDEX,
        real=FixedEvaluator(1.0),
    )

    with pytest.raises(ValueError, match="incomplete"):
        channel.evaluate(None)


def test_convert_optical_property_between_nk_and_eps():
    nk = np.array([1.5 + 0.1j, 2.0 + 0.2j])
    eps = convert_optical_property(nk, "nk", "eps")

    assert np.allclose(eps, nk**2)
    assert np.allclose(convert_optical_property(eps, "eps", "nk"), np.sqrt(eps))
    assert convert_optical_property(nk, "nk", "nk") is nk


def test_convert_optical_property_rejects_unsupported_conversion():
    with pytest.raises(NotImplementedError, match="not implemented"):
        convert_optical_property(1.0, "alpha", "nk")


def test_legacy_property_name_helpers():
    assert property_from_legacy_name("eps") == OpticalProperty.PERMITTIVITY
    assert legacy_name_for_property(OpticalProperty.REFRACTIVE_INDEX) == "nk"

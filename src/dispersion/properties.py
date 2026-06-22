"""Optical property types and representation conversions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np


class OpticalProperty(str, Enum):
    """Supported complex optical-property representations."""

    REFRACTIVE_INDEX = "nk"
    PERMITTIVITY = "eps"
    ABSORPTION_COEFFICIENT = "alpha"

    @classmethod
    def from_value(cls, value: str | "OpticalProperty") -> "OpticalProperty":
        if isinstance(value, cls):
            return value
        value = value.lower()
        aliases = {
            "n": cls.REFRACTIVE_INDEX,
            "k": cls.REFRACTIVE_INDEX,
            "nk": cls.REFRACTIVE_INDEX,
            "refractive_index": cls.REFRACTIVE_INDEX,
            "refractive-index": cls.REFRACTIVE_INDEX,
            "eps": cls.PERMITTIVITY,
            "epsilon": cls.PERMITTIVITY,
            "permittivity": cls.PERMITTIVITY,
            "alpha": cls.ABSORPTION_COEFFICIENT,
            "absorption": cls.ABSORPTION_COEFFICIENT,
            "absorption_coefficient": cls.ABSORPTION_COEFFICIENT,
            "absorption-coefficient": cls.ABSORPTION_COEFFICIENT,
        }
        try:
            return aliases[value]
        except KeyError as exc:
            raise ValueError("unsupported optical property {}".format(value)) from exc


@dataclass
class OpticalPropertyChannel:
    """A complex optical property backed by spectral data evaluators."""

    property_type: OpticalProperty
    real: Any = None
    imag: Any = None
    complex: Any = None

    def evaluate(self, spectrum: Any) -> Any:
        if self.complex is not None:
            return self.complex.evaluate(spectrum)
        if self.real is None or self.imag is None:
            raise ValueError("optical property channel is incomplete")
        return self.real.evaluate(spectrum) + 1j * self.imag.evaluate(spectrum)


def property_from_legacy_name(name: str) -> OpticalProperty:
    """Convert the historical Material.data['name'] value to an enum."""
    return OpticalProperty.from_value(name)


def legacy_name_for_property(property_type: OpticalProperty | str) -> str:
    """Return the file/API name used by the historical material data dict."""
    return OpticalProperty.from_value(property_type).value


def convert_optical_property(
    values: Any,
    source: OpticalProperty | str,
    target: OpticalProperty | str,
) -> Any:
    """Convert complex optical-property values between supported forms."""
    source_property = OpticalProperty.from_value(source)
    target_property = OpticalProperty.from_value(target)
    if source_property == target_property:
        return values
    if source_property == OpticalProperty.PERMITTIVITY:
        if target_property == OpticalProperty.REFRACTIVE_INDEX:
            return np.sqrt(values)
    elif source_property == OpticalProperty.REFRACTIVE_INDEX:
        if target_property == OpticalProperty.PERMITTIVITY:
            return np.power(values, 2)
    raise NotImplementedError(
        "conversion from {} to {} is not implemented".format(
            source_property.value, target_property.value
        )
    )

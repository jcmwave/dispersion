"""spectrum is an array of data which defines a physical spectrum

A Spectrum is a numpy array with an associated type which describes
the physical quantity (e.g. wavelength, energy, etc.) and a unit
for specifiying the SI unit of the spectrum (e.g. meter, electronVolt)
"""
from __future__ import annotations

from enum import Enum
from typing import Any

import numpy as np
import scipy.constants as constants


class SpectrumType(Enum):
    """Supported physical spectral quantities."""

    WAVELENGTH = "wavelength"
    FREQUENCY = "frequency"
    ENERGY = "energy"
    ANGULAR_FREQUENCY = "angularfrequency"
    WAVENUMBER = "wavenumber"


class SpectrumUnit(Enum):
    """Supported units for spectral quantities."""

    METER = ("m", SpectrumType.WAVELENGTH, ("meter", "metre", "m"), "m", "m")
    CENTIMETER = (
        "cm",
        SpectrumType.WAVELENGTH,
        ("centimeter", "centimetre", "cm"),
        "cm",
        "cm",
    )
    MICROMETER = (
        "um",
        SpectrumType.WAVELENGTH,
        ("micrometer", "micrometre", "um", "μm"),
        "μm",
        "um",
    )
    NANOMETER = (
        "nm",
        SpectrumType.WAVELENGTH,
        ("nanometer", "nanometre", "nm"),
        "nm",
        "nm",
    )
    ANGSTROM = (
        "a",
        SpectrumType.WAVELENGTH,
        ("a", "angstrom", "Å"),
        "Å",
        "angstrom",
    )
    HERTZ = ("hz", SpectrumType.FREQUENCY, ("hertz", "hz"), "Hz", "Hz")
    ELECTRONVOLT = ("ev", SpectrumType.ENERGY, ("electronvolt", "ev"), "eV", "eV")
    PER_SECOND = (
        "1/s",
        SpectrumType.ANGULAR_FREQUENCY,
        ("1/s", "rad/s"),
        "1/s",
        "1/s",
    )
    INVERSE_CENTIMETER = (
        "1/cm",
        SpectrumType.WAVENUMBER,
        ("1/cm",),
        "1/cm",
        "1/cm",
    )

    def __init__(
        self,
        canonical: str,
        spectrum_type: SpectrumType,
        aliases: tuple[str, ...],
        display_label: str,
        ascii_label: str,
    ) -> None:
        self.canonical = canonical
        self.spectrum_type = spectrum_type
        self.aliases = aliases
        self.display_label = display_label
        self.ascii_label = ascii_label


SpectrumTypeInput = SpectrumType | str
SpectrumUnitInput = SpectrumUnit | str

def safe_inverse(values: Any) -> Any:
    '''
    returns the inverse of a scalar or array while
    converting values of 0 to inf and values of inf to 0
    '''
    if isinstance(values,np.ndarray):
        inverse = safe_inverse_array(values)
    else:
        inverse = safe_inverse_scalar(values)
    return inverse

def safe_inverse_array(values: Any) -> Any:
    '''
    takes the inverse of an array while converting values of 0 to inf
    and values of inf to 0
    '''
    values = np.array(values, dtype=float, copy=False)
    inverse = np.array(values, copy=True)
    zero_ind = values == 0.0
    inf_ind = values == np.inf
    safe_inv_ind = ~ (zero_ind | inf_ind)
    inverse[zero_ind] = np.inf
    inverse[inf_ind] = 0.0
    inverse[safe_inv_ind] = 1.0/values[safe_inv_ind]
    return inverse

def safe_inverse_scalar(value: Any) -> Any:
    '''
    takes the inverse of a scalar while converting values of 0 to inf
    and values of inf to 0
    '''
    if value == 0.0:
        return np.inf
    elif value == np.inf:
        return 0.0
    else:
        return 1.0/value

def frequency_to_standard(unit: SpectrumUnitInput, values: Any) -> Any:
    """converts frequency values to standardised representation"""
    unit = Spectrum.standardise_unit(SpectrumType.FREQUENCY, unit)
    if unit is not SpectrumUnit.HERTZ:
        raise NotImplementedError("support for frequency units other " +
                                  "than Hz not implemented")
    inverse = safe_inverse(values)
    converted_values = constants.c*inverse
    return converted_values


def energy_to_standard(unit: SpectrumUnitInput, values: Any) -> Any:
    """converts energy values to standardised representation"""
    unit = Spectrum.standardise_unit(SpectrumType.ENERGY, unit)
    if unit is not SpectrumUnit.ELECTRONVOLT:
        raise NotImplementedError("support for energy units other " +
                                  "than eV not implemented")
    inverse = safe_inverse(values)
    converted_values = (constants.h*constants.c/(constants.e))*inverse
    return converted_values


def ang_freq_to_standard(unit: SpectrumUnitInput, values: Any) -> Any:
    """converts angular frequency values to standardised representation"""
    unit = Spectrum.standardise_unit(SpectrumType.ANGULAR_FREQUENCY, unit)
    if unit is not SpectrumUnit.PER_SECOND:
        raise NotImplementedError("support for angular frequency " +
                                  "units other than 1/s " +
                                  "not implemented")
    inverse = safe_inverse(values)
    converted_values = 2*np.pi*constants.c*inverse
    return converted_values


def wavenumber_to_standard(unit: SpectrumUnitInput, values: Any) -> Any:
    """converts wavenumber values to standardised representation"""
    unit = Spectrum.standardise_unit(SpectrumType.WAVENUMBER, unit)
    if unit is not SpectrumUnit.INVERSE_CENTIMETER:
        raise NotImplementedError("support for wavenumber units " +
                                  "other than 1/cm not implemented")
    inverse = safe_inverse(values)
    converted_values = 2*np.pi*inverse*1e-2
    return converted_values


def wavelength_to_standard(unit: SpectrumUnitInput, values: Any) -> Any:
    """converts wavelength values to standardised representation"""
    unit = Spectrum.standardise_unit(SpectrumType.WAVELENGTH, unit)
    if unit is SpectrumUnit.NANOMETER:
        converted_values = values*1e-9
    elif unit is SpectrumUnit.CENTIMETER:
       converted_values = values*1e-2
    elif unit is SpectrumUnit.MICROMETER:
        converted_values = values*1e-6
    elif unit is SpectrumUnit.ANGSTROM:
        converted_values = values*1e-10
    elif unit is SpectrumUnit.METER:
        converted_values = values
    else:
        raise ValueError(f"unknown wavelength unit for conversion {unit}")
    return converted_values

def to_wavelength(unit: SpectrumUnitInput, values: Any) -> Any:
    """converts values from standard to wavelength representation"""
    unit = Spectrum.standardise_unit(SpectrumType.WAVELENGTH, unit)
    if unit is SpectrumUnit.METER:
        converted_values = values
    elif unit is SpectrumUnit.CENTIMETER:
        converted_values = values*1e2
    elif unit is SpectrumUnit.NANOMETER:
        converted_values = values*1e9
    elif unit is SpectrumUnit.MICROMETER:
        converted_values = values*1e6
    elif unit is SpectrumUnit.ANGSTROM:
        converted_values = values*1e10
    else:
        raise ValueError(f"unknown wavelength unit for conversion {unit}")
    return converted_values

def to_frequency(unit: SpectrumUnitInput, values: Any) -> Any:
    """converts values from standard to frequency representation"""
    unit = Spectrum.standardise_unit(SpectrumType.FREQUENCY, unit)
    if unit is not SpectrumUnit.HERTZ:
        raise NotImplementedError("support for frequency units " +
                                  "other than Hz not implemented")
    inverse = safe_inverse(values)
    return constants.c * inverse

def to_energy(unit: SpectrumUnitInput, values: Any) -> Any:
    """converts values from standard to energy representation"""
    unit = Spectrum.standardise_unit(SpectrumType.ENERGY, unit)
    if unit is not SpectrumUnit.ELECTRONVOLT:
        raise NotImplementedError("support for energy units " +
                                  " other than eV not implemented")
    inverse = safe_inverse(values)
    return (constants.h*constants.c/(constants.e))*inverse

def to_ang_freq(unit: SpectrumUnitInput, values: Any) -> Any:
    """converts values from standard to angular frequency representation"""
    unit = Spectrum.standardise_unit(SpectrumType.ANGULAR_FREQUENCY, unit)
    if unit is not SpectrumUnit.PER_SECOND:
        raise NotImplementedError("support for angular frequency units " +
                                  "other than 1/s not implemented")
    inverse = safe_inverse(values)
    return 2*np.pi*constants.c*inverse

def to_wavenumber(unit: SpectrumUnitInput, values: Any) -> Any:
    """converts values from standard to wavenumber representation"""
    unit = Spectrum.standardise_unit(SpectrumType.WAVENUMBER, unit)
    if unit is not SpectrumUnit.INVERSE_CENTIMETER:
        raise NotImplementedError("support for wavenumber units" +
                                  " other than 1/cm not implemented")
    inverse = safe_inverse(values)
    return 2*np.pi*inverse*1e-2

class Spectrum(object):
    '''
    Class for converting between wavelength/frequency/energy
    when defining spectral quantities
    '''

    SPECTRUM_TYPES = {
        spectrum_type.value: {
            unit.canonical for unit in SpectrumUnit
            if unit.spectrum_type is spectrum_type
        }
        for spectrum_type in SpectrumType
    }

    UNIT_TYPES = {unit.canonical: set(unit.aliases) for unit in SpectrumUnit}

    DISPLAY_NAMES = {unit.canonical: unit.display_label for unit in SpectrumUnit}

    def __init__(
        self,
        values: Any,
        spectrum_type: SpectrumTypeInput = SpectrumType.WAVELENGTH,
        unit: SpectrumUnitInput = SpectrumUnit.METER,
    ) -> None:
        self.spectrum_type = self.standardise_type(spectrum_type)
        self.unit = self.standardise_unit(self.spectrum_type, unit)
        if isinstance(values, (list, tuple)):
            values = np.array(values)
        if not ( isinstance(values, np.ndarray) or
                 isinstance(values, (float, int, np.number))):
            raise ValueError("values must be array like or float")

        self.values = values
        self.standard_rep = None  # values in standardised representation
        self.standardise_values(values)

    @staticmethod
    def standardise_type(spectrum_type: SpectrumTypeInput) -> SpectrumType:
        """Convert a user-facing spectrum type value to a SpectrumType enum."""
        if isinstance(spectrum_type, SpectrumType):
            return spectrum_type
        test_str = spectrum_type.lower()
        for spectrum_type_enum in SpectrumType:
            if test_str == spectrum_type_enum.value:
                return spectrum_type_enum
        valid = [spectrum_type_enum.value for spectrum_type_enum in SpectrumType]
        raise ValueError("spectrum type [{}] not valid, valid types are {}".format(
            spectrum_type, valid))

    @staticmethod
    def standardise_unit(
        spectrum_type: SpectrumTypeInput,
        unit: SpectrumUnitInput,
    ) -> SpectrumUnit:
        """takes a spectrum_type and unit string and returns them in a
        standardised form"""
        spectrum_type_enum = Spectrum.standardise_type(spectrum_type)
        unit_enum = Spectrum._normalise_unit(unit)
        if unit_enum.spectrum_type is not spectrum_type_enum:
            valid_units = [unit.canonical for unit in SpectrumUnit
                           if unit.spectrum_type is spectrum_type_enum]
            raise ValueError("unit [{}] invalid valid units for type {} are {}".format(
                unit, spectrum_type_enum.value, valid_units))
        return unit_enum

    @staticmethod
    def _normalise_unit(unit: SpectrumUnitInput) -> SpectrumUnit:
        if isinstance(unit, SpectrumUnit):
            return unit
        test_str = unit.lower()
        for unit_enum in SpectrumUnit:
            if test_str in {alias.lower() for alias in unit_enum.aliases}:
                return unit_enum
        aliases = {unit_enum.canonical: sorted(unit_enum.aliases)
                   for unit_enum in SpectrumUnit}
        raise ValueError("unit [{}] invalid, valid units and aliases are {}".format(
            unit, aliases))

    @staticmethod
    def canonical_type(spectrum_type: SpectrumTypeInput) -> str:
        """Return the canonical string for a spectrum type."""
        return Spectrum.standardise_type(spectrum_type).value

    @staticmethod
    def canonical_unit(unit: SpectrumUnitInput) -> str:
        """Return the canonical string for a unit."""
        return Spectrum._normalise_unit(unit).canonical

    def get_type_unit_string(self, ascii_only: bool = False) -> str:
        """formats the unit and spectrum_type for display as an axis label"""
        unit_str = self.display_string(self.unit, ascii_only=ascii_only)
        type_str = self.canonical_type(self.spectrum_type)
        return "{} ({})".format(type_str, unit_str)

    def contains(self, other: "Spectrum") -> bool:
        """detects if the values of another Spectrum object are
        completely contained within the range of the values defined
        in this Spectrum object"""
        other_values = other.convert_to(self.spectrum_type, self.unit)
        other_min = np.min(other_values)
        other_max = np.max(other_values)
        self_min = np.min(self.values)
        self_max = np.max(self.values)
        out_of_range = None
        if other_min < self_min:
            out_of_range = other_min
        elif other_max > self_max:
            out_of_range = other_max
        if out_of_range is not None:
            dsu = self.display_string(self.unit)  # display string unit
            spectrum_type = self.canonical_type(self.spectrum_type)
            raise ValueError("evaluation requested for " +
                             "{} {} {}, ".format(spectrum_type,
                                                  out_of_range,
                                                  dsu) +
                             "but valid range is {} {} < {} < {} {}".format(
                                  self_min, dsu, spectrum_type,
                                  self_max, dsu))

        return True

    @staticmethod
    def check_type(type_to_check: SpectrumTypeInput, is_type: SpectrumTypeInput) -> bool:
        """test if two spectrum_type strings are equal taking aliases
        into account"""
        return (Spectrum.standardise_type(type_to_check) is
                Spectrum.standardise_type(is_type))

    @staticmethod
    def check_unit(unit: SpectrumUnitInput, is_unit: SpectrumUnitInput) -> bool:
        """test if two unit strings are equal taking aliases
        into account"""
        return Spectrum._normalise_unit(unit) is Spectrum._normalise_unit(is_unit)

    @staticmethod
    def display_string(unit: SpectrumUnitInput, ascii_only: bool = False) -> str:
        """gets the SI standard form of a unit string for printing"""
        unit_enum = Spectrum._normalise_unit(unit)
        if ascii_only:
            return unit_enum.ascii_label
        return unit_enum.display_label

    def standardise_values(self, values: Any) -> None:
        """check if we need to convert the value in order to obtain
        the wavelength/meter representation"""
        if not (self.spectrum_type is SpectrumType.WAVELENGTH and
                self.unit is SpectrumUnit.METER):
            self.standard_rep = self.convert_from(self.spectrum_type,
                                                  self.unit, values)
        else:
            self.standard_rep = values

    @staticmethod
    def convert_from(
        spectrum_type: SpectrumTypeInput,
        unit: SpectrumUnitInput,
        values: Any,
    ) -> Any:
        """
        converts units from given type into wavelength/meter representation
        """
        spectrum_type = Spectrum.standardise_type(spectrum_type)
        unit = Spectrum.standardise_unit(spectrum_type, unit)

        convert_methods = {SpectrumType.FREQUENCY: frequency_to_standard,
                           SpectrumType.ENERGY: energy_to_standard,
                           SpectrumType.ANGULAR_FREQUENCY: ang_freq_to_standard,
                           SpectrumType.WAVENUMBER: wavenumber_to_standard,
                           SpectrumType.WAVELENGTH: wavelength_to_standard}

        converted_values = convert_methods[spectrum_type](unit, values)
        return converted_values

    def convert_to(
        self,
        spectrum_type: SpectrumTypeInput,
        unit: SpectrumUnitInput,
        in_place: bool = False,
    ) -> Any:
        """
        converts units from wavelength/meter representation to given type/unit

        Internal conversion results are not rounded. Use tolerance-based
        comparisons for converted floating point values and apply any display
        rounding explicitly at user-facing boundaries.
        """
        spectrum_type = Spectrum.standardise_type(spectrum_type)
        unit = Spectrum.standardise_unit(spectrum_type, unit)
        values = self.standard_rep

        convert_methods = {SpectrumType.FREQUENCY: to_frequency,
                           SpectrumType.ENERGY: to_energy,
                           SpectrumType.ANGULAR_FREQUENCY: to_ang_freq,
                           SpectrumType.WAVENUMBER: to_wavenumber,
                           SpectrumType.WAVELENGTH: to_wavelength}

        converted_values = convert_methods[spectrum_type](unit, values)
        if in_place:
            self.values = converted_values
            self.spectrum_type = spectrum_type
            self.unit = unit
            return None
        else:
            return converted_values

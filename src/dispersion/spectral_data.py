"""describes spectrally dependent data

spectral_data implements the abstract base class SpectralData which
defines a material parameter which has a spectral dependence (e.g.
refractive index, permittivity). Each of the subclasses must implement
the evaluate method which returns the material parameter for a given
Spectrum object.

Classes
-------
SpectralData
    abstract base class
Constant: SpectralData
    for values that are independent of the spectrum
Interpolation: SpectralData
    for tabulated data values
Notes
-----
for analytical model classes see :mod:`dispersion.models`
"""
from abc import ABC, abstractmethod
from typing import Any
from typing import TypeAlias

import numpy as np
from scipy.interpolate import interp1d, splrep, splev
from dispersion.spectrum import Spectrum, SpectrumTypeInput, SpectrumUnitInput
from dispersion.io import _numeric_to_string_table


NumericArray: TypeAlias = np.ndarray[Any, Any]
SpectrumLike: TypeAlias = Spectrum | NumericArray | list[float] | tuple[float, ...] | float | int
ValidRange: TypeAlias = SpectrumLike
EvaluatedData: TypeAlias = Any


class SpectralData(ABC):
    '''
    Base class for defining a quantity (e.g. refactive index)
    which is defined over a given spectrum (see class Spectrum).
    '''

    def __init__(self, valid_range: ValidRange,
                 spectrum_type: SpectrumTypeInput = 'wavelength',
                 unit: SpectrumUnitInput = 'nm') -> None:
        self.spectrum_type = Spectrum.standardise_type(spectrum_type)
        self.unit = Spectrum.standardise_unit(self.spectrum_type, unit)
        self.valid_range = Spectrum(valid_range,
                                    spectrum_type=self.spectrum_type,
                                    unit=self.unit)

    def suggest_spectrum(self) -> Spectrum:
        """for plotting the spectral data we take a geometrically
        spaced set of values"""
        lower_bound = np.min(self.valid_range.values)
        upper_bound = np.max(self.valid_range.values)
        suggest = np.geomspace(lower_bound, upper_bound, num=1000)
        return Spectrum(suggest,
                        spectrum_type=self.spectrum_type,
                        unit=self.unit)

    @abstractmethod
    def evaluate(self, spectrum: Spectrum) -> EvaluatedData:
        """returns the value of the spectral data for the given spectrum"""
        raise NotImplementedError("This method should be overridden by a subclass")

    def _metadata_dict(self, data_type: str) -> dict[str, Any]:
        """Return serialized fields common to all spectral-data variants."""
        return {
            'DataType': data_type,
            'ValidRange': _numeric_to_string_table(self.valid_range.values),
            'SpectrumType': Spectrum.canonical_type(self.spectrum_type),
            'Unit': Spectrum.canonical_unit(self.unit),
        }

class Constant(SpectralData):
    """for spectral data values that are independent of the spectrum"""

    def __init__(self, constant: Any, valid_range: ValidRange = (0, np.inf),
                 spectrum_type: str = 'wavelength',
                 unit: str = 'm') -> None:
        super(Constant, self).__init__(valid_range,
                                       spectrum_type=spectrum_type,
                                       unit=unit)
        self.constant = constant

    def evaluate(self, spectrum: Spectrum) -> EvaluatedData:
        """returns the value of the spectral data for the given spectrum"""
        self.valid_range.contains(spectrum)
        if isinstance(spectrum.values, (list, tuple, np.ndarray)):
            return self.constant * np.ones(len(spectrum.values))
        return self.constant

    def dict_repr(self) -> dict[str, Any]:
        """
        return a dictionary representation of the object
        """
        data = self._metadata_dict("constant")
        data['Value'] = self.constant
        return data

class Extrapolation(SpectralData):
    """
    for extending spectral data outside of the valid range.
    Use with caution
    """
    def __init__(self, spectral_data: SpectralData, extended_spectrum: Spectrum,
                 spline_order: int = 2) -> None:
        self.base_spectral_data = spectral_data
        self.spline_order = spline_order
        extrap_spectrum = self.get_extrap_spectrum(extended_spectrum)
        min_range = float(np.min(extrap_spectrum.values))
        max_range = float(np.max(extrap_spectrum.values))
        spectrum_type = self.base_spectral_data.spectrum_type
        unit = self.base_spectral_data.unit
        super(Extrapolation, self).__init__((min_range, max_range),
                                            spectrum_type=spectrum_type,
                                            unit=unit)
        self.extrapolate_data()

    def get_extrap_spectrum(self,extended_spectrum: Spectrum) -> Spectrum:
        """
        takes a Spectrum object with one or two values possibly lying outside
        the base spectral range. Raises an error if the values do not lie
        outside the base spectral range. returns a new length two spectrum
        that gives the lower and upper bound for an extrapolation
        """
        base_spectrum = self.base_spectral_data.valid_range
        converted_values = extended_spectrum.convert_to(
            spectrum_type=base_spectrum.spectrum_type,
            unit=base_spectrum.unit,
        )
        new_range = np.array(base_spectrum.values)
        converted_array = np.asarray(converted_values)
        if converted_array.ndim > 0:
            # extrapolation both upper and lower
            extrap_values = converted_array
            if extrap_values.size > 2:
                raise ValueError("extrapolation spectrum may contain at most" +
                                 "2 values not {}".format(extrap_values.size))
            for extrap_val in extrap_values:
                new_range = self.validate_extrap_val(extrap_val, new_range)
        else:
            # upper or lower
            extrap_val = converted_array.item()
            new_range = self.validate_extrap_val(extrap_val, new_range)

        return Spectrum(new_range,
                        spectrum_type= base_spectrum.spectrum_type,
                        unit= base_spectrum.unit)

    def validate_extrap_val(self,extrap_val: Any,base_range: Any) -> Any:
        """
        checks if extrap_val lies outside base_range and replaces the relevant
        value in base_range with extrap_val.
        """
        if extrap_val < base_range[0]:
            base_range[0] = extrap_val
        elif extrap_val > base_range[1]:
            base_range[1] = extrap_val
        else:
            raise ValueError("extrapolation value of " +
                             "{} ".format(extrap_val) +
                             "lies inside the defined range " +
                             "{}".format(base_range) +
                             " therefore extrapolation is not necessary")
        return base_range


    def extrapolate_data(self) -> None:
        """makes a spline base on the base data for future lookup"""
        spectrum = self.base_spectral_data.suggest_spectrum()
        evaluation = self.base_spectral_data.evaluate(spectrum)
        self.extrapolation = splrep(spectrum.values, evaluation,
                                    k=self.spline_order)

    def evaluate(self, spectrum: Spectrum) -> EvaluatedData:
        """returns the value of the spectral data for the fiven spectrum"""
        try:
            self.base_spectral_data.valid_range.contains(spectrum)
            return self.base_spectral_data.evaluate(spectrum)
        except ValueError as e:
            converted_values = spectrum.convert_to(self.spectrum_type, self.unit)
            converted_spectrum = Spectrum(converted_values,
                                          self.spectrum_type,
                                          self.unit)
            self.valid_range.contains(converted_spectrum)
            return splev(converted_spectrum.values,self.extrapolation)


class Interpolation(SpectralData):
    """for spectral data values that are from tabulated data"""

    def __init__(self, data: NumericArray, spectrum_type: str = 'wavelength',
                 unit: str = 'm', interp_order: int = 1) -> None:
        self.data = data
        self.interp_order = interp_order
        min_range = np.min(data[:, 0])
        max_range = np.max(data[:, 0])
        super(Interpolation, self).__init__((min_range, max_range),
                                            spectrum_type=spectrum_type,
                                            unit=unit)
        self.interpolate_data()

    def interpolate_data(self) -> None:
        """interpolates the data for future lookup"""
        self.interpolation = interp1d(self.data[:, 0], self.data[:, 1],
                                      kind=self.interp_order)

    def evaluate(self, spectrum: Spectrum) -> EvaluatedData:
        """returns the value of the spectral data for the fiven spectrum"""

        values = spectrum.convert_to(self.spectrum_type, self.unit)
        values = self._clip_values_to_range(values)
        return self.interpolation(values)

    def _clip_values_to_range(self, values: Any) -> Any:
        """Clip values that only exceed interpolation bounds by roundoff."""
        values_array = np.asarray(values)
        lower_bound = np.min(self.data[:, 0])
        upper_bound = np.max(self.data[:, 0])
        below_range = values_array < lower_bound
        above_range = values_array > upper_bound
        close_to_lower = np.isclose(values_array, lower_bound,
                                    rtol=1e-12, atol=0.0)
        close_to_upper = np.isclose(values_array, upper_bound,
                                    rtol=1e-12, atol=0.0)
        out_of_range = ((below_range & ~close_to_lower) |
                        (above_range & ~close_to_upper))
        if np.any(out_of_range):
            self.valid_range.contains(Spectrum(values,
                                               self.spectrum_type,
                                               self.unit))
        clipped_values = np.where(below_range & close_to_lower,
                                  lower_bound,
                                  values_array)
        clipped_values = np.where(above_range & close_to_upper,
                                  upper_bound,
                                  clipped_values)
        if np.isscalar(values):
            return clipped_values.item()
        return clipped_values

    def dict_repr(self) -> dict[str, Any]:
        """
        return a dictionary representation of the object
        """
        data = self._metadata_dict("tabulated")
        data['Data'] = _numeric_to_string_table(self.data)
        return data

"""Analytical spectral models for optical-property datasets."""

from typing import Any

import numpy as np

from dispersion.io import _numeric_to_string_table
from dispersion.spectral_data import SpectralData
from dispersion.spectrum import Spectrum


class Model(SpectralData):
    """For spectral data values depending on model parameters."""

    def __init__(self, model_parameters: Any, valid_range: Any, spectrum_type: str = 'wavelength',
                 unit: str = 'm') -> None:
        self.model_parameters = model_parameters
        super(Model, self).__init__(valid_range,
                                    spectrum_type=spectrum_type,
                                    unit=unit)
        self.required_spectrum_type: str | None = None # set in subclass
        self.required_unit: str | None = None # set in subclass
        self.output: str | None = None # set in subclass

    def validate_spectrum_type(self) -> None:
        tmp_spectrum = Spectrum(1.0,
                                spectrum_type=self.spectrum_type,
                                unit=self.unit)

        if (self.required_spectrum_type is not None and
                not Spectrum.check_type(tmp_spectrum.spectrum_type,
                                        self.required_spectrum_type)):
            raise ValueError("spectrum_type for model " +
                             "<{}> must".format(type(self).__name__) +
                             " be {}".format(self.required_spectrum_type))

        if (self.required_unit is not None and
                not Spectrum.check_unit(tmp_spectrum.unit, self.required_unit)):
            raise ValueError("unit for model " +
                             "<{}> must".format(type(self).__name__) +
                             "be {}".format(self.required_unit))

    def dict_repr(self) -> dict[str, Any]:
        """
        return a dictionary representation of the object
        """
        data: dict[str, Any] = {}
        data['DataType'] = "model " + type(self).__name__
        data['ValidRange'] = _numeric_to_string_table(self.valid_range.values)
        data['SpectrumType'] = Spectrum.canonical_type(self.spectrum_type)
        data['Unit'] = Spectrum.canonical_unit(self.unit)
        data['Yields'] = self.output
        data['Parameters'] = _numeric_to_string_table(self.model_parameters)
        return data

    def input_output(self) -> None:
        """defines the required inputs and the output spectrum type"""
        raise NotImplementedError("this abstract method needs to be"+
                                  "overridden by a subclass")

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        raise NotImplementedError("this abstract method needs to be"+
                                  "overridden by a subclass")

    def preprocess(self, spectrum: Spectrum) -> tuple[Any, Any]:
        """
        check range of spectrum, convert to correct sType and unit and return
        an object with the same tensor order (scalar|vector) with values set
        to 1.0
        """
        self.valid_range.contains(spectrum)
        new_spectrum = spectrum.convert_to(self.spectrum_type,
                                           self.unit)
        if isinstance(spectrum.values, (list, tuple, np.ndarray)):
            ones: Any = np.ones(new_spectrum.shape)
        else:
            ones = 1.0

        return ones, new_spectrum


class Sellmeier(Model):

    '''
    requires wavelength input in micrometers
    returns real part of refractive index only
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(Sellmeier, self).__init__(model_parameters, valid_range,
                                        spectrum_type=spectrum_type,
                                        unit=unit)
        self.required_spectrum_type = 'wavelength'
        self.required_unit = 'um'
        self.output = 'n'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, wavelengths] = self.preprocess(spectrum)
        rhs = self.model_parameters[0]*ones
        wvlsq = np.power(wavelengths, 2)
        for iterc in range(len(self.model_parameters[1::2])):
            cupper = self.model_parameters[iterc*2+1]
            clower = self.model_parameters[iterc*2+2]
            rhs += cupper*wvlsq/(wvlsq-clower**2)
        ref_index = np.sqrt(rhs+1.0)
        return ref_index


class Sellmeier2(Model):

    '''
    requires wavelength input in micrometers
    returns real part of refractive index only
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(Sellmeier2, self).__init__(model_parameters, valid_range,
                                         spectrum_type=spectrum_type,
                                         unit=unit)
        self.required_spectrum_type = 'wavelength'
        self.required_unit = 'um'
        self.output = 'n'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, wavelengths] = self.preprocess(spectrum)
        rhs = self.model_parameters[0]*ones
        wvlsq = np.power(wavelengths, 2)
        for iterc in range(len(self.model_parameters[1::2])):
            cupper = self.model_parameters[iterc*2+1]
            clower = self.model_parameters[iterc*2+2]
            rhs += cupper*wvlsq/(wvlsq-clower)
        ref_index = np.sqrt(rhs+1.0)
        return ref_index


class Polynomial(Model):

    '''
    requires wavelength input in micrometers
    returns real part of refractive index only
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(Polynomial, self).__init__(model_parameters, valid_range,
                                         spectrum_type=spectrum_type,
                                         unit=unit)
        self.required_spectrum_type = 'wavelength'
        self.required_unit = 'um'
        self.output = 'n'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, wavelengths] = self.preprocess(spectrum)
        rhs = self.model_parameters[0]*ones

        for iterc in range(len(self.model_parameters[1::2])):
            c_multi = self.model_parameters[iterc*2+1]
            c_power = self.model_parameters[iterc*2+2]
            rhs += c_multi*np.power(wavelengths, c_power)
        ref_index = np.sqrt(rhs)
        return ref_index


class RefractiveIndexInfo(Model):

    '''
    requires wavelength input in micrometers
    returns real part of refractive index only
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(RefractiveIndexInfo, self).__init__(model_parameters, valid_range,
                                                  spectrum_type=spectrum_type,
                                                  unit=unit)
        self.required_spectrum_type = 'wavelength'
        self.required_unit = 'um'
        self.output = 'n'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, wavelengths] = self.preprocess(spectrum)
        rhs = self.model_parameters[0]*ones
        wvlsq = np.power(wavelengths, 2)
        for iterc in range(len(self.model_parameters[1:8:4])):
            c_multi_upper = self.model_parameters[iterc*4+1]
            c_power_upper = self.model_parameters[iterc*4+2]
            c_multi_lower = self.model_parameters[iterc*4+3]
            c_power_lower = self.model_parameters[iterc*4+4]
            rhs += (c_multi_upper*np.power(wavelengths, c_power_upper)/
                    (wvlsq-np.power(c_multi_lower, c_power_lower)))
        for iterc in range(len(self.model_parameters[9::2])):
            c_multi = self.model_parameters[iterc*2+9]
            c_power = self.model_parameters[iterc*2+10]
            rhs += c_multi*np.power(wavelengths, c_power)
        ref_index = np.sqrt(rhs)
        return ref_index


class Cauchy(Model):

    '''
    requires wavelength input in micrometers
    returns real part of refractive index only
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(Cauchy, self).__init__(model_parameters, valid_range,
                                     spectrum_type=spectrum_type,
                                     unit=unit)
        self.required_spectrum_type = 'wavelength'
        self.required_unit = 'um'
        self.output = 'n'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, wavelengths] = self.preprocess(spectrum)
        rhs = self.model_parameters[0]*ones
        for iterc in range(len(self.model_parameters[1::2])):
            c_multi = self.model_parameters[iterc*2+1]
            c_power = self.model_parameters[iterc*2+2]
            rhs += c_multi*np.power(wavelengths, c_power)
        ref_index = rhs
        return ref_index


class Gases(Model):

    '''
    requires wavelength input in micrometers
    returns real part of refractive index only
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(Gases, self).__init__(model_parameters, valid_range,
                                    spectrum_type=spectrum_type,
                                    unit=unit)
        self.required_spectrum_type = 'wavelength'
        self.required_unit = 'um'
        self.output = 'n'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, wavelengths] = self.preprocess(spectrum)
        rhs = self.model_parameters[0]*ones
        wvlinvsq = np.power(wavelengths, -2)
        for iterc in range(len(self.model_parameters[1::2])):
            cupper = self.model_parameters[iterc*2+1]
            clower = self.model_parameters[iterc*2+2]
            rhs += cupper/(clower-wvlinvsq)
        ref_index = rhs+1.0
        return ref_index


class Herzberger(Model):

    '''
    requires wavelength input in micrometers
    returns real part of refractive index only
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(Herzberger, self).__init__(model_parameters, valid_range,
                                         spectrum_type=spectrum_type,
                                         unit=unit)
        self.required_spectrum_type = 'wavelength'
        self.required_unit = 'um'
        self.output = 'n'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, wavelengths] = self.preprocess(spectrum)
        rhs = self.model_parameters[0]*ones
        wvlsq = np.power(wavelengths, 2)
        rhs += self.model_parameters[1]*np.power(wvlsq-0.028, -1)
        rhs += self.model_parameters[2]*np.power(wvlsq-0.028, -2)
        rhs += self.model_parameters[3]*wvlsq
        rhs += self.model_parameters[4]*np.power(wavelengths, 4)
        rhs += self.model_parameters[5]*np.power(wavelengths, 6)

        ref_index = rhs
        return ref_index


class Retro(Model):

    '''
    requires wavelength input in micrometers
    returns real part of refractive index only
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(Retro, self).__init__(model_parameters, valid_range,
                                    spectrum_type=spectrum_type,
                                    unit=unit)
        self.required_spectrum_type = 'wavelength'
        self.required_unit = 'um'
        self.output = 'n'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, wavelengths] = self.preprocess(spectrum)
        rhs = self.model_parameters[0]*ones
        wvlsq = np.power(wavelengths, 2)
        rhs += self.model_parameters[1]*wvlsq/(wvlsq-self.model_parameters[2])
        rhs += self.model_parameters[3]*wvlsq

        tmp_p = -2*rhs/(1-rhs)
        tmp_q = -1/(1-rhs)

        ref_index = -0.5*tmp_p + np.sqrt(np.power(0.5*tmp_p, 2) - tmp_q)
        return ref_index


class Exotic(Model):

    '''
    requires wavelength input in micrometers
    returns real part of refractive index only
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(Exotic, self).__init__(model_parameters, valid_range,
                                     spectrum_type=spectrum_type,
                                     unit=unit)
        self.required_spectrum_type = 'wavelength'
        self.required_unit = 'um'
        self.output = 'n'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, wavelengths] = self.preprocess(spectrum)
        rhs = self.model_parameters[0]*ones
        wvlsq = np.power(wavelengths, 2)

        rhs += self.model_parameters[1]*wvlsq/(wvlsq - self.model_parameters[2])
        rhs += (self.model_parameters[3]*(wavelengths -self.model_parameters[4])/
                (np.power(wavelengths - self.model_parameters[4], 2) +
                 self.model_parameters[5]))
        ref_index = np.sqrt(rhs)
        return ref_index


class Drude(Model):

    '''
    requires energy input in eV
    returns real and imaginary parts of permittivity
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(Drude, self).__init__(model_parameters, valid_range,
                                    spectrum_type=spectrum_type,
                                    unit=unit)
        self.required_spectrum_type = 'energy'
        self.required_unit = 'ev'
        self.output = 'eps'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, energies] = self.preprocess(spectrum)
        omega_p = self.model_parameters[0] # plasma frequency in eV
        loss = self.model_parameters[1] # loss in eV
        return ones - omega_p**2/(np.power(energies, 2)+1j*loss*energies)


class DrudeLorentz(Model):

    '''
    requires energy input in eV
    returns real and imaginary parts of permittivity
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(DrudeLorentz, self).__init__(model_parameters, valid_range,
                                           spectrum_type=spectrum_type,
                                           unit=unit)
        self.required_spectrum_type = 'energy'
        self.required_unit = 'ev'
        self.output = 'eps'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, energies] = self.preprocess(spectrum)
        omega_p = self.model_parameters[0] # plasma frequency in eV
        pol_str = self.model_parameters[1] # pole strength (0.<#<1.)
        w_res = self.model_parameters[2] # frequency of Lorentz pole in eV
        loss = self.model_parameters[3] # loss in eV
        return ones +  np.conj(pol_str*omega_p**2/((w_res**2-np.power(energies, 2))+1j*loss*energies))


class TaucLorentz(Model):
    '''
    requires energy input in eV
    returns real and imaginary parts of permittivity
    '''
    def __init__(self, model_parameters: Any, valid_range: Any,
                 spectrum_type: str = 'wavelength', unit: str = 'm') -> None:
        super(TaucLorentz, self).__init__(model_parameters, valid_range,
                                           spectrum_type=spectrum_type,
                                           unit=unit)
        self.required_spectrum_type = 'energy'
        self.required_unit = 'ev'
        self.output = 'eps'
        self.validate_spectrum_type()

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, energies] = self.preprocess(spectrum)
        A = self.model_parameters[0] # oscillator strength
        E0 = self.model_parameters[1] # pole energy
        C = self.model_parameters[2] # pole broadening
        Eg = self.model_parameters[3] # optical bandgap energy
        eps_inf = self.model_parameters[4] # high frequency limit of the real part of permittivity
        eps_imag = self._calc_eps_imag(ones, energies, A, E0, C, Eg)
        eps_real = self._calc_eps_real(energies, A, E0, C, Eg, eps_inf)
        eps = eps_real + 1j*eps_imag
        return eps

    def _calc_eps_imag(self, ones: Any, energies: Any, A: Any, E0: Any, C: Any, Eg: Any) -> Any:
        eps_imag = ones
        E = energies[energies>=Eg]
        eps_imag[energies>=Eg] = ( (1./E) *A*E0*C*(E-Eg)**2 /
                                   ((E**2-E0**2)**2+C**2*E**2))
        eps_imag[energies<Eg] = 0.0
        return eps_imag

    def _calc_eps_real(self, energies: Any, A: Any, E0: Any, C: Any, Eg: Any, eps_inf: Any) -> Any:
        E = energies
        alpha_ln = ((Eg**2-E0**2)*E**2 +
                    Eg**2*C**2 -
                    E0**2*(E0**2+3*Eg**2))
        alpha_atan = (E**2-E0**2)*(E0**2+Eg**2) + Eg**2*C**2
        alpha = np.sqrt(4*E0**2-C**2)
        gamma = np.sqrt(E0**2 -0.5*C**2)
        zeta4 = (E**2-gamma**2)**2 + 0.25*alpha**2*C**2

        part1 = (0.5*(A*C*alpha_ln/(np.pi*zeta4*alpha*E0)) *
                 np.log( (E0**2+Eg**2+alpha*Eg)/(E0**2+Eg**2-alpha*Eg)))

        part2 = ((-1*A*alpha_atan/(np.pi*zeta4*E0)) *
                 (np.pi - np.arctan( (2*Eg+alpha)/C) +
                  np.arctan( (-2*Eg+alpha)/C)))

        # From original paper, seems to be wrong
        # part3 = ((2.*A*E0*C/(np.pi*zeta4)) *
        #          (Eg*(E**2-gamma**2)*
        #           (np.pi+2*np.arctan2((gamma**2-Eg**2),(alpha*C)))))

        part3_1 = (4.*A*E0/(np.pi*zeta4*alpha))
        part3_2 = Eg*(E**2-gamma**2)
        part3_3 = ( np.arctan2(alpha+2*Eg,C) +
                    np.arctan2(alpha-2*Eg,C))
        part3 = part3_1 * part3_2 * part3_3

        part4 = ((-A*E0*C/(np.pi*zeta4))*
                 ((E**2+Eg**2)/E) *
                 np.log( np.abs(E-Eg)/(E+Eg)))

        part5 = ((2.*A*E0*C*Eg/(np.pi*zeta4)) *
                 np.log( (np.abs(E-Eg)*(E+Eg))/
                         np.sqrt((E0**2-Eg**2)**2+Eg**2*C**2)))

        eps_real = eps_inf + part1 + part2 + part3 + part4 +part5
        return eps_real


class Fano(Model):

    '''
    this model can be applied to scattering cross sections
    requires energy input in eV
    returns real and imaginary parts of scattering cross section
    '''
    def input_output(self) -> None:
        """defines the required inputs and the output spectrum type"""
        self.required_spectrum_type = 'energy'
        self.required_unit = 'ev'
        self.output = 'scattering_cross_setion'

    def evaluate(self, spectrum: Spectrum) -> Any:
        """returns the value of the spectral data for the given spectrum"""
        [ones, energies] = self.preprocess(spectrum)
        q = self.model_parameters[0] # Fano parameter
        e_r = self.model_parameters[1] # resonant energy in eV
        gamma = self.model_parameters[2] # loss in eV
        epsilon =  2*(energies-e_r)/gamma
        #loss = self.model_parameters[1] # loss in eV
        norm = (1+q**2)
        sigma = (1/norm) *(epsilon+q)**2 / (epsilon**2+1)
        return sigma


__all__ = [
    "Model",
    "Sellmeier",
    "Sellmeier2",
    "Polynomial",
    "RefractiveIndexInfo",
    "Cauchy",
    "Gases",
    "Herzberger",
    "Retro",
    "Exotic",
    "Drude",
    "DrudeLorentz",
    "TaucLorentz",
    "Fano",
]

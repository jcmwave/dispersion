import pytest
import numpy as np
from dispersion import Material
from dispersion import OpticalProperty
from dispersion import Spectrum
from dispersion import Writer

@pytest.fixture
def spectrum():
    spectrum = Spectrum(0.5, unit='um')
    yield spectrum

@pytest.fixture
def material_files(tmp_path):
    data = np.array([[0.4, 1.7, 0.10],
                     [0.5, 1.6, 0.05],
                     [0.6, 1.5, 0.00],
                     [0.7, 1.4, 0.00]])
    material = Material(tabulated_nk=data,
                        spectrum_type='wavelength',
                        unit='micrometer')

    txt_path = tmp_path / "sample.txt"
    yml_path = tmp_path / "sample.yml"
    nk_path = tmp_path / "sample.nk"
    Writer(str(txt_path), material).write_file()
    Writer(str(yml_path), material).write_file()
    nk_path.write_text(
        "; SPECTRUMTYPE: wavelength\n"
        "; UNIT: angstrom\n"
        "; DATATYPE: tabulated nk\n"
        "4000 1.7 0.10\n"
        "5000 1.6 0.05\n"
        "6000 1.5 0.00\n"
        "7000 1.4 0.00\n",
        encoding="utf-8",
    )
    return {"txt": txt_path, "yml": yml_path, "nk": nk_path}

def test_mat_init(spectrum):
    md = Material(fixed_n=1.0)
    n = md.get_nk_data(spectrum)
    assert np.isclose(np.real(n), 1.0)
    assert np.isclose(np.imag(n), 0.0)

def test_property_channel_api(spectrum):
    md = Material(fixed_nk=2.0 + 0.5j)
    assert OpticalProperty.REFRACTIVE_INDEX in md.properties
    nk = md.evaluate_property(spectrum, OpticalProperty.REFRACTIVE_INDEX)
    eps = md.evaluate_property(spectrum, OpticalProperty.PERMITTIVITY)
    assert np.isclose(nk, 2.0 + 0.5j)
    assert np.isclose(eps, (2.0 + 0.5j) ** 2)


def test_tabulated_material_passes_interp_order_to_dataset():
    data = np.array([[0.4, 1.4],
                     [0.5, 1.5],
                     [0.6, 1.6]])

    md = Material(tabulated_n=data,
                  spectrum_type='wavelength',
                  unit='micrometer',
                  interp_order=0)

    assert md.data['real'].interp_order == 0


def test_material_rejects_invalid_interp_order():
    data = np.array([[0.4, 1.4],
                     [0.5, 1.5],
                     [0.6, 1.6]])

    with pytest.raises(TypeError, match="interp_order"):
        Material(tabulated_n=data,
                 spectrum_type='wavelength',
                 unit='micrometer',
                 interp_order='linear')

def test_from_yml_file(spectrum, material_files):
    md = Material(file_path=str(material_files["yml"]),
                  spectrum_type='wavelength',
                  unit='micrometer')
    n = md.get_nk_data(spectrum)
    assert np.isclose(np.real(n), 1.6)
    assert np.isclose(np.imag(n), 0.05)

def test_from_txt_file(spectrum, material_files):
    md = Material(file_path=str(material_files["txt"]),
                  spectrum_type='wavelength',
                  unit='micrometer')
    n = md.get_nk_data(spectrum)
    assert np.isclose(np.real(n), 1.6)
    assert np.isclose(np.imag(n), 0.05)

def test_from_nk_file(spectrum, material_files):
    md = Material(file_path=str(material_files["nk"]),
                  spectrum_type='wavelength',
                  unit='angstrom')
    n = md.get_nk_data(spectrum)
    assert np.isclose(np.real(n), 1.6)
    assert np.isclose(np.imag(n), 0.05)


def test_from_model(spectrum):
    wp = 8.55 # eV
    loss = 18.4e-3 #eV
    model_kw = {'name':'Drude','parameters':[wp, loss],
                'valid_range':[0.0, np.inf],
                'spectrum_type':'energy', 'unit':'ev'}
    md = Material(model_kw=model_kw)
    n = md.get_nk_data(spectrum)

    assert np.isclose(np.real(n), 0.013366748652710245)
    assert np.isclose(np.imag(n), 3.2997524521729824)

if __name__ == "__main__":
    pass

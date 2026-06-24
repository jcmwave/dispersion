import numpy as np
import pytest

from dispersion import Material, Reader, Spectrum


def test_reader_loads_headerless_text_file(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "0.4 1.7 0.10\n"
        "0.5 1.6 0.05\n"
        "0.6 1.5 0.00\n",
        encoding="utf-8",
    )

    reader = Reader(str(file_path), default_unit="micrometer")
    file_data = reader.read_file()
    dataset = file_data["Datasets"][0]

    assert dataset["DataType"] == "tabulated nk"
    assert dataset["SpectrumType"] == "wavelength"
    assert dataset["Unit"] == "micrometer"
    assert reader.generated_header_text == (
        "# SPECTRUMTYPE: wavelength\n"
        "# UNIT: micrometer\n"
        "# DATATYPE: tabulated nk\n"
    )


def test_material_loads_headerless_text_file_with_defaults(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "0.4 1.7 0.10\n"
        "0.5 1.6 0.05\n"
        "0.6 1.5 0.00\n",
        encoding="utf-8",
    )

    material = Material(file_path=str(file_path), unit="micrometer")
    n = material.get_nk_data(Spectrum(0.5, unit="micrometer"))

    assert np.isclose(np.real(n), 1.6)
    assert np.isclose(np.imag(n), 0.05)
    assert material.generated_header_text == (
        "# SPECTRUMTYPE: wavelength\n"
        "# UNIT: micrometer\n"
        "# DATATYPE: tabulated nk\n"
    )


def test_reader_uses_existing_header_values_and_fills_missing(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "# NAME: Example\n"
        "# UNIT: nanometer\n"
        "400 1.7\n"
        "500 1.6\n"
        "600 1.5\n",
        encoding="utf-8",
    )

    reader = Reader(str(file_path), default_unit="micrometer")
    file_data = reader.read_file()
    dataset = file_data["Datasets"][0]

    assert file_data["MetaData"]["Name"] == "Example"
    assert dataset["DataType"] == "tabulated n"
    assert dataset["Unit"] == "nanometer"
    assert reader.generated_header_text == (
        "# NAME: Example\n"
        "# SPECTRUMTYPE: wavelength\n"
        "# UNIT: nanometer\n"
        "# DATATYPE: tabulated n\n"
    )


def test_reader_writes_header_sidecar(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("0.4 1.7 0.10\n0.5 1.6 0.05\n", encoding="utf-8")

    reader = Reader(str(file_path), default_unit="micrometer")
    reader.read_file()
    sidecar_path = reader.write_header_sidecar()

    assert sidecar_path == str(file_path) + ".dispersion-header"
    assert (tmp_path / "sample.txt.dispersion-header").read_text(
        encoding="utf-8"
    ) == reader.generated_header_text


def test_reader_prepends_generated_header_with_backup(tmp_path):
    file_path = tmp_path / "sample.txt"
    original_text = "0.4 1.7 0.10\n0.5 1.6 0.05\n"
    file_path.write_text(original_text, encoding="utf-8")

    reader = Reader(str(file_path), default_unit="micrometer")
    reader.read_file()
    backup_path = reader.prepend_generated_header()

    assert backup_path == str(file_path) + ".bak"
    assert (
        tmp_path / "sample.txt.bak"
    ).read_text(encoding="utf-8") == original_text
    assert file_path.read_text(encoding="utf-8") == (
        reader.generated_header_text + original_text
    )


def test_reader_uses_semicolon_header_for_nk_files(tmp_path):
    file_path = tmp_path / "sample.nk"
    file_path.write_text("4000 1.7 0.10\n5000 1.6 0.05\n", encoding="utf-8")

    reader = Reader(str(file_path), default_unit="angstrom")
    reader.read_file()

    assert reader.generated_header_text == (
        "; SPECTRUMTYPE: wavelength\n"
        "; UNIT: angstrom\n"
        "; DATATYPE: tabulated nk\n"
    )


def test_reader_requires_data_type_for_unrecognized_column_count(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "0.4 1.7 0.10 2.1\n0.5 1.6 0.05 2.0\n",
        encoding="utf-8",
    )

    reader = Reader(str(file_path))
    with pytest.raises(ValueError, match="cannot infer DataType"):
        reader.read_file()


def test_reader_can_use_default_data_type_for_unrecognized_column_count(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "0.4 1.7 0.10 2.1\n0.5 1.6 0.05 2.0\n",
        encoding="utf-8",
    )

    reader = Reader(str(file_path), default_data_type="tabulated eps")
    file_data = reader.read_file()

    assert file_data["Datasets"][0]["DataType"] == "tabulated eps"


def test_reader_rejects_unknown_yaml_file_key(tmp_path):
    file_path = tmp_path / "sample.yml"
    file_path.write_text(
        "UNKNOWN: value\n"
        "DATA:\n"
        "  - type: tabulated n\n"
        "    data: |\n"
        "      0.4 1.7\n"
        "      0.5 1.6\n",
        encoding="utf-8",
    )

    with pytest.raises(KeyError, match="UNKNOWN"):
        Reader(str(file_path)).read_file()


def test_reader_rejects_unknown_yaml_dataset_key(tmp_path):
    file_path = tmp_path / "sample.yml"
    file_path.write_text(
        "DATA:\n"
        "  - type: tabulated n\n"
        "    data: |\n"
        "      0.4 1.7\n"
        "      0.5 1.6\n"
        "    unexpected: value\n",
        encoding="utf-8",
    )

    with pytest.raises(KeyError, match="UNEXPECTED"):
        Reader(str(file_path)).read_file()

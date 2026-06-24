import importlib
import os
import subprocess
import sys

import pytest

config = importlib.import_module("dispersion.config")


def make_config(tmp_path):
    return {
        "Path": str(tmp_path),
        "File": "catalogue.csv",
        "Interactive": False,
        "WarnMissingPackages": True,
        "Modules": {
            "UserData": True,
            "RefractiveIndexInfo": False,
        },
        "ReferenceSpectrum": {
            "Value": 632.8,
            "SpectrumType": "wavelength",
            "Unit": "nanometer",
        },
    }


def test_validate_config_accepts_valid_config(tmp_path):
    config.validate_config(make_config(tmp_path))


def test_validate_config_rejects_missing_database_directory(tmp_path):
    cfg = make_config(tmp_path)
    cfg["Path"] = str(tmp_path / "missing")

    with pytest.raises(OSError, match="directory path"):
        config.validate_config(cfg)


def test_validate_config_rejects_wrong_type(tmp_path):
    cfg = make_config(tmp_path)
    cfg["Interactive"] = "False"

    with pytest.raises(ValueError, match="must be of type"):
        config.validate_config(cfg)


def test_default_config_uses_user_config_dir(monkeypatch, tmp_path):
    user_home = tmp_path / "home"
    user_home.mkdir()
    (user_home / ".config").mkdir()
    monkeypatch.setenv("HOME", str(user_home))
    monkeypatch.setattr(config, "PLATFORM", "Linux")

    cfg = config.default_config()

    assert cfg["Path"] == os.path.join(str(user_home), ".config", "dispersion")
    assert cfg["File"] == "catalogue.csv"
    assert cfg["ReferenceSpectrum"]["Unit"] == "nanometer"
    assert os.path.isdir(cfg["Path"])


def test_write_and_read_config_round_trip(tmp_path, monkeypatch):
    cfg = make_config(tmp_path)
    monkeypatch.setattr(config, "_get_config_dir", lambda: str(tmp_path))

    config.write_config(cfg)
    loaded = config.read_config()

    assert loaded["Path"] == cfg["Path"]
    assert loaded["Modules"]["UserData"] is True
    assert loaded["ReferenceSpectrum"]["Value"] == 632.8


def test_package_import_does_not_create_default_config_dir(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(home)
    src_path = os.path.join(os.path.dirname(__file__), "..", "src")
    env["PYTHONPATH"] = os.pathsep.join(
        path for path in [os.path.abspath(src_path), env.get("PYTHONPATH", "")] if path
    )

    subprocess.run([sys.executable, "-c", "import dispersion"],
                   check=True,
                   env=env)

    assert not os.path.exists(os.path.join(str(home), ".config", "dispersion"))

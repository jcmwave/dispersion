#!/usr/bin/env bash
set -euo pipefail

PYTHONS=("3.11" "3.12" "3.13" "3.14")
CHANNEL="${CONDA_CHANNEL:-conda-forge}"
BUILD_PYTHON="${BUILD_PYTHON:-3.14}"

if ! command -v conda >/dev/null 2>&1; then
    echo "conda is required but was not found on PATH" >&2
    exit 1
fi

env_exists() {
    conda env list | awk '{print $1}' | grep -qx "$1"
}

ensure_env() {
    local env_name="$1"
    local python_version="$2"

    if env_exists "${env_name}"; then
        echo "==> Reusing ${env_name}"
    else
        echo "==> Creating ${env_name} with Python ${python_version}"
        conda create -y -n "${env_name}" -c "${CHANNEL}" "python=${python_version}" pip
    fi
}

for py in "${PYTHONS[@]}"; do
    env_name="dispersion-py${py/./}"
    ensure_env "${env_name}" "${py}"

    echo "==> Testing on Python ${py}"
    conda run -n "${env_name}" python -m pip install --upgrade pip
    conda run -n "${env_name}" python -m pip install -e ".[test,type]"
    conda run -n "${env_name}" python -m mypy
    conda run -n "${env_name}" python -m pytest
done

echo "==> Clearing old build artifacts"
rm -rf build dist

ensure_env dispersion-build "${BUILD_PYTHON}"

echo "==> Building package"
conda run -n dispersion-build python -m pip install --upgrade pip
conda run -n dispersion-build python -m pip install build twine
conda run -n dispersion-build python -m build
conda run -n dispersion-build python -m twine check dist/*

ensure_env dispersion-wheel-test "${BUILD_PYTHON}"

echo "==> Smoke-testing wheel"
conda run -n dispersion-wheel-test python -m pip install --upgrade pip
conda run -n dispersion-wheel-test python -m pip install --force-reinstall dist/*.whl
conda run -n dispersion-wheel-test python -m pip check
conda run -n dispersion-wheel-test python -c "import dispersion; print(dispersion.__version__)"
conda run -n dispersion-wheel-test dispersion_setup --help
conda run -n dispersion-wheel-test dispersion_catalogue_rebuild --help

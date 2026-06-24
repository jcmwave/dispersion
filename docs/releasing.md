# Releasing

## PyPI

Releases are published by GitHub Actions using PyPI trusted publishing. Configure
the PyPI project to trust the `publish-to-pypi.yml` workflow in the
`jcmwave/dispersion` repository.

To release:

1. Tag the version with the existing `vX.Y.Z` format.
2. Create and publish a GitHub release for that tag.
3. Confirm the workflow builds the sdist and wheel, then publishes them to PyPI.

Local release checks:

```bash
python3 -m pip install -e ".[test]"
python3 -m pytest
python3 -m build
python3 -m twine check dist/*
```

## conda-forge

Do not maintain the conda-forge recipe in this repository. Submit the initial
recipe through `conda-forge/staged-recipes`; after acceptance, maintain updates
in the generated feedstock.

Generate the starting recipe with:

```bash
grayskull pypi --use-v1-format --strict-conda-forge dispersion
```

Recipe guidance:

- Use `noarch: python`.
- Set `python_min` to `3.11`.
- Include the `dispersion_setup` and `dispersion_catalogue_rebuild` entry points
  in the recipe build section.
- Host requirements: `python`, `pip`, `setuptools`, `setuptools-scm`, `wheel`.
- Run requirements: `python >=3.11`, `numpy`, `scipy`, `pandas`, `ruamel.yaml`.
- Tests: import `dispersion`, run `pip check`, and run
  `dispersion_setup --help` plus `dispersion_catalogue_rebuild --help`.

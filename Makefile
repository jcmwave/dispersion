.PHONY: check lint security type-check test check-conda clean-artifacts

check: lint security type-check test

lint:
	python -m ruff check src tests

security:
	python -m bandit -q -r src

type-check:
	python -m mypy

test:
	python -m pytest --cov=dispersion --cov-report=term-missing

check-conda:
	bash tools/check-conda.sh

clean-artifacts:
	rm -rf build dist

.PHONY: check type-check check-conda clean-artifacts

check: type-check
	python -m pytest

type-check:
	python -m mypy

check-conda:
	bash tools/check-conda.sh

clean-artifacts:
	rm -rf build dist

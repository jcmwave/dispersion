.PHONY: check-conda clean-artifacts

check-conda:
	bash tools/check-conda.sh

clean-artifacts:
	rm -rf build dist

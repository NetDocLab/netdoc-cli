# Development tasks of netdoc-cli, used locally and by the CI pipeline.
.PHONY: all install update lint unit-test integration-test test doc

ifeq ($(CI),true)
# Pipeline: check only, never modify files
RUFF_CHECK_ARGS    :=
RUFF_FORMAT_REPAIR :=
else
# Local: fix what can be fixed, but still exit with an error if anything changed
RUFF_CHECK_ARGS    := --fix --exit-non-zero-on-fix
RUFF_FORMAT_REPAIR := || { poetry run ruff format . && exit 1; }
endif

all: install update test doc

install:
	poetry install --no-interaction --no-ansi

update:
	poetry add netdoc-sdk@latest
	# No upper bound: netdoc-cli must always accept the latest SDK
	sed -i.bak -E 's/(netdoc-sdk \(>=[^,]+),<[^)]*\)/\1)/' pyproject.toml && rm pyproject.toml.bak
	poetry update netdoc
	poetry lock
	poetry run python ./update_data.py
	python -m venv .venv-sbom
	.venv-sbom/bin/pip install .
	poetry run cyclonedx-py environment .venv-sbom/bin/python -o sbom-cyclonedx.json
	rm -rf .venv-sbom
	poetry run cyclonedx-py poetry -o sbom-cyclonedx-dev.json

lint:
	poetry run ruff check $(RUFF_CHECK_ARGS) --output-format=full
	poetry run ruff format . --check --diff $(RUFF_FORMAT_REPAIR)
	poetry run pre-commit run --all-files
	poetry run mypy src/

unit-test:
	poetry run pytest -c tests/unit/pytest.ini --rootdir . tests/unit --tb=short --cov=src --cov-report=term-missing --cov-fail-under=20

integration-test:
	poetry run pytest tests/integration --tb=short --no-cov

test: lint unit-test integration-test

doc:
	poetry run mkdocs build --strict

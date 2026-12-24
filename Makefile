.PHONY: install update lint test

install:
	python -m pip install -e . pytest pyyaml ruff

# Regenerate commands from ../netdoc/docs/api/openapi.yaml
update:
	python update_data.py

lint:
	ruff check .
	ruff format --check .

test:
	pytest

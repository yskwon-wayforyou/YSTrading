.PHONY: lint format test install editable regress build-dist smoke-ml release-check freeze-desktop

PYTHON ?= python3

editable:
	pip install -e ".[gui,dev]"

lint:
	ruff check packages tests scripts
	ruff format --check packages tests scripts

format:
	ruff format packages tests scripts
	ruff check packages tests scripts --fix

test:
	pytest -q

regress: lint test

smoke-ml:
	$(PYTHON) scripts/smoke_ml_baseline.py
	@tmpdir=$$($(PYTHON) -c "import tempfile; print(tempfile.mkdtemp())"); \
	train-demo-model --output "$$tmpdir" && \
	pytest -q tests/unit/test_ml_demo_pipeline.py

release-check: regress smoke-ml

build-dist:
	$(PYTHON) -m build

freeze-desktop:
	$(PYTHON) scripts/build_desktop_bundle.py

install: editable

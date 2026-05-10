.PHONY: lint format test install editable regress build-dist smoke-ml release-check freeze-desktop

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
	python scripts/smoke_ml_baseline.py
	@tmpdir=$$(python -c "import tempfile; print(tempfile.mkdtemp())"); \
	train-demo-model --output "$$tmpdir" && \
	pytest -q tests/unit/test_ml_demo_pipeline.py

release-check: regress smoke-ml

build-dist:
	python -m build

freeze-desktop:
	python scripts/build_desktop_bundle.py

install: editable

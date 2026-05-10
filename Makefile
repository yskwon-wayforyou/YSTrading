.PHONY: lint format test install editable

editable:
	pip install -e ".[gui,dev]"

lint:
	ruff check packages tests
	ruff format --check packages tests

format:
	ruff format packages tests
	ruff check packages tests --fix

test:
	pytest -q

install: editable

# AGENTS.md

## Cursor Cloud specific instructions

This is a Python project (`auto_stock_trading`). The repository is currently in an early/skeleton state with only a `.gitignore` and `README.md`.

### Environment

- **Python**: 3.12 (system-installed at `/usr/bin/python3`)
- **Virtual environment**: `.venv/` at the workspace root. Activate with `source .venv/bin/activate`.
- **Dev tools installed in venv**: `ruff` (linting), `pytest` (testing), `mypy` (type checking)
- The `python3.12-venv` system package must be installed for `python3 -m venv` to work. The update script handles venv creation.

### Lint / Test / Build

- **Lint**: `source .venv/bin/activate && ruff check .`
- **Test**: `source .venv/bin/activate && pytest`
- **Type check**: `source .venv/bin/activate && mypy .`

### Notes

- No application code, `requirements.txt`, or `pyproject.toml` exists yet. When dependencies are added, update the update script to install them (e.g., `pip install -r requirements.txt` or `pip install -e .`).
- The `.gitignore` covers Python, Django, Flask, Celery, Redis, RabbitMQ, Jupyter, and Streamlit patterns, hinting at possible future tech choices.

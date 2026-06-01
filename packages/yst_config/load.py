"""Load YAML configuration — OPS-003 §8."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

_REPO_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_PATH = _REPO_ROOT / "config" / "defaults.yaml"


def load_config(path: Path | None = None) -> dict[str, Any]:
    cfg_path = path or _DEFAULT_PATH
    if not cfg_path.is_file():
        raise FileNotFoundError(f"config not found: {cfg_path}")
    raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"config root must be a mapping: {cfg_path}")
    return _expand_paths(raw)


def _expand_paths(node: Any) -> Any:
    if isinstance(node, dict):
        return {k: _expand_paths(v) for k, v in node.items()}
    if isinstance(node, list):
        return [_expand_paths(v) for v in node]
    if isinstance(node, str) and node.startswith("~/"):
        return str(Path(node).expanduser())
    return node

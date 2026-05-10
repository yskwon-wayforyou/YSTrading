#!/usr/bin/env python3
"""Thin launcher when running ``python scripts/kis_vault_tool.py`` without editable install."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages"))

from kis_core.vault_cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())

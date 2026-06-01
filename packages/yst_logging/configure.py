"""Logging bootstrap — OPS-003."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any, Optional

from yst_logging.filters import SensitiveFilter
from yst_logging.json_formatter import JsonLineFormatter


def configure_logging(
    *,
    level: str = "INFO",
    log_dir: Optional[Path] = None,
    mask_secrets: bool = True,
    json_lines: bool = True,
    to_stderr: bool = True,
) -> None:
    """Configure root logger with JSON file + optional stderr."""
    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))

    formatter: logging.Formatter
    if json_lines:
        formatter = JsonLineFormatter()
    else:
        formatter = logging.Formatter("%(levelname)s %(name)s %(message)s")

    filt = SensitiveFilter() if mask_secrets else None

    if log_dir is not None:
        log_dir.mkdir(parents=True, exist_ok=True)
        date = __import__("datetime").date.today().isoformat()
        path = log_dir / f"yst_{date}.log"
        fh = RotatingFileHandler(path, maxBytes=50 * 1024 * 1024, backupCount=30)
        fh.setFormatter(formatter)
        if filt:
            fh.addFilter(filt)
        root.addHandler(fh)

    if to_stderr:
        sh = logging.StreamHandler()
        sh.setFormatter(formatter)
        if filt:
            sh.addFilter(filt)
        root.addHandler(sh)


def configure_logging_from_config(cfg: dict[str, Any]) -> None:
    logging_cfg = cfg.get("logging") or {}
    raw_dir = logging_cfg.get("dir", "~/.YSTrading/logs")
    log_dir = Path(str(raw_dir)).expanduser() if logging_cfg.get("dir") else None
    configure_logging(
        level=str(logging_cfg.get("level", "INFO")),
        log_dir=log_dir,
        mask_secrets=bool(logging_cfg.get("mask_secrets", True)),
        json_lines=bool(logging_cfg.get("json_lines", True)),
    )

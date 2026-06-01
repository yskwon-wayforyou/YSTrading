#!/usr/bin/env python3
"""Collect diagnostic bundle for bug reports — OPS-004 / P5-05."""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path


def _safe_read(path: Path, limit: int = 200_000) -> str:
    if not path.is_file():
        return ""
    data = path.read_bytes()[:limit]
    return data.decode("utf-8", errors="replace")


def collect(out_zip: Path) -> Path:
    from kis_core.user_paths import user_data_root

    root = user_data_root()
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "platform": platform.platform(),
    }
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("manifest.json", json.dumps(manifest, indent=2))
        for name in ("gui_settings.json", "events.sqlite3"):
            p = root / name
            if p.is_file():
                zf.write(p, arcname=f"user_data/{name}")
        cfg = Path.home() / ".YSTrading" / "config" / "defaults.yaml"
        if cfg.is_file():
            zf.write(cfg, arcname="config/defaults.yaml")
        log_dir = root / "logs"
        if log_dir.is_dir():
            for lf in sorted(log_dir.glob("*.log"))[:5]:
                zf.writestr(f"logs/{lf.name}", _safe_read(lf))
    return out_zip


def main() -> None:
    p = argparse.ArgumentParser(description="OPS-004 diagnostic pack")
    p.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("artifacts/diagnostic-pack.zip"),
    )
    args = p.parse_args()
    path = collect(args.output)
    print(path)


if __name__ == "__main__":
    main()

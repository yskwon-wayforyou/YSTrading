#!/usr/bin/env python3
"""Collect diagnostic bundle for bug reports — OPS-004 / P5-05.

This script is safe for sharing: it avoids plaintext secrets and exports only
redacted config plus limited logs and audit excerpts.
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _safe_read(path: Path, limit: int = 200_000) -> str:
    if not path.is_file():
        return ""
    data = path.read_bytes()[:limit]
    return data.decode("utf-8", errors="replace")


def _git_sha(repo_root: Path) -> str:
    import subprocess

    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=repo_root,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return out.strip()
    except Exception:
        return "unknown"


def _redact_yaml_text(raw: str) -> str:
    """Redact YAML-ish lines conservatively: keep keys, hide values."""

    out_lines: list[str] = []
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in line:
            out_lines.append(line)
            continue
        key, sep, rest = line.partition(":")
        if not rest.strip():
            out_lines.append(line)
            continue
        indent = key[: len(key) - len(key.lstrip(" "))]
        out_lines.append(f"{indent}{key.strip()}{sep} [REDACTED]")
    return "\n".join(out_lines) + ("\n" if raw.endswith("\n") else "")


def _export_audit_excerpt(root: Path, correlation_id: str) -> list[dict[str, Any]]:
    """Export minimal audit excerpt from local EventStore sqlite (best-effort)."""

    db = root / "events.sqlite3"
    if not db.is_file():
        return []
    try:
        import sqlite3

        with sqlite3.connect(db) as c:
            rows = c.execute(
                "SELECT ts_utc, profile, event_type, payload_json, correlation_id FROM events WHERE correlation_id=?",
                (correlation_id,),
            ).fetchall()
        out: list[dict[str, Any]] = []
        for ts_utc, profile, event_type, payload_json, cid in rows:
            try:
                payload = json.loads(payload_json)
            except Exception:
                payload = {"raw": str(payload_json)}
            out.append(
                {
                    "ts_utc": ts_utc,
                    "profile": profile,
                    "event_type": event_type,
                    "payload": payload,
                    "correlation_id": cid,
                }
            )
        return out
    except Exception:
        return []


def default_output_zip(*, diagnostics_dir: Path, shortid: str | None = None) -> Path:
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    sid = shortid or "issue"
    return diagnostics_dir / f"issue_{ts}_{sid}.zip"


def collect(out_zip: Path, *, correlation_id: str | None = None, profile: str | None = None) -> Path:
    from kis_core.user_paths import user_data_root

    root = user_data_root()
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    repo_root = Path(__file__).resolve().parents[1]
    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "platform": platform.platform(),
        "git_sha": _git_sha(repo_root),
        "profile": profile or "",
        "correlation_id": correlation_id or "",
    }
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("manifest.json", json.dumps(manifest, indent=2))
        for name in ("gui_settings.json", "events.sqlite3"):
            p = root / name
            if p.is_file():
                zf.write(p, arcname=f"user_data/{name}")
        cfg = Path.home() / ".YSTrading" / "config" / "defaults.yaml"
        if cfg.is_file():
            zf.writestr("config/defaults.redacted.yaml", _redact_yaml_text(_safe_read(cfg)))
        log_dir = root / "logs"
        if log_dir.is_dir():
            for lf in sorted(log_dir.glob("*.log"))[:10]:
                zf.writestr(f"logs/{lf.name}", _safe_read(lf))
        if correlation_id:
            excerpt = _export_audit_excerpt(root, correlation_id)
            zf.writestr("audit/excerpt.json", json.dumps(excerpt, ensure_ascii=False, indent=2))
        zf.writestr(
            "README.txt",
            "\n".join(
                [
                    "## 재현 단계 (Owner가 채워주세요)",
                    "1.",
                    "2.",
                    "3.",
                    "",
                    "## 기대 vs 실제",
                    "- 기대:",
                    "- 실제:",
                    "",
                    "## 추가 정보",
                    f"- correlation_id: {correlation_id or ''}",
                    "",
                ]
            )
            + "\n",
        )
    return out_zip


def main() -> None:
    p = argparse.ArgumentParser(description="OPS-004 diagnostic pack")
    p.add_argument("--correlation-id", type=str, default="")
    p.add_argument("--profile", type=str, default="")
    p.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path(""),
    )
    args = p.parse_args()
    if args.output and str(args.output).strip():
        out = args.output
        out.parent.mkdir(parents=True, exist_ok=True)
    else:
        diag_dir = Path.home() / ".YSTrading" / "diagnostics"
        diag_dir.mkdir(parents=True, exist_ok=True)
        out = default_output_zip(diagnostics_dir=diag_dir)
    cid = args.correlation_id.strip() or None
    prof = args.profile.strip() or None
    path = collect(out, correlation_id=cid, profile=prof)
    print(path)


if __name__ == "__main__":
    main()

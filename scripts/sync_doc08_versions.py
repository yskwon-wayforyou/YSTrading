#!/usr/bin/env python3
"""Update VERSIONS_* block in doc/08 from requirements-ml.lock (pykrx/pandas/numpy)."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "requirements-ml.lock"
DOC = ROOT / "doc" / "08-opensource-and-data-sources.md"


def pinned_versions(lock_text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in lock_text.splitlines():
        m = re.match(r"([a-z0-9][a-z0-9_-]*[a-z0-9])==([0-9][^\s#]*)", line, re.I)
        if m:
            out[m.group(1).lower()] = m.group(2)
    return out


def main() -> None:
    pins = pinned_versions(LOCK.read_text(encoding="utf-8"))
    wanted = ("pykrx", "pandas", "numpy")
    table_lines = [
        "<!-- VERSIONS_START — sync with requirements-ml.lock at repo root -->",
        "",
        "| 패키지 | 버전 |",
        "|--------|------|",
    ]
    for w in wanted:
        if w in pins:
            table_lines.append(f"| `{w}` | {pins[w]} |")
    table_lines.append("")
    table_lines.append("<!-- VERSIONS_END -->")
    block = "\n".join(table_lines)

    doc = DOC.read_text(encoding="utf-8")
    start = doc.find("<!-- VERSIONS_START")
    end = doc.find("<!-- VERSIONS_END -->")
    if start == -1 or end == -1:
        raise SystemExit("markers missing")
    end += len("<!-- VERSIONS_END -->")
    DOC.write_text(doc[:start] + block + doc[end:], encoding="utf-8")
    print(block)


if __name__ == "__main__":
    main()

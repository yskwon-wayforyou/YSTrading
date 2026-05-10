"""로컬 앱 디렉터리 `.env`에 키-값 줄을 병합(비밀은 로그 출력 금지)."""

from __future__ import annotations

import json
import re
from pathlib import Path


def _strip_wrapped(raw: str) -> str:
    s = raw.strip()
    if len(s) >= 2 and ((s[0] == s[-1] == '"') or (s[0] == s[-1] == "'")):
        return s[1:-1]
    return s


def load_flat_dotenv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.is_file():
        return out
    pat = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")
    for ln in path.read_text(encoding="utf-8").splitlines():
        t = ln.strip()
        if not t or t.startswith("#"):
            continue
        m = pat.match(t)
        if not m:
            continue
        out[m.group(1)] = _strip_wrapped(m.group(2))
    return out


def upsert_flat_dotenv(path: Path, updates: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cur = load_flat_dotenv(path)
    cur.update(updates)
    lines = [f"{k}={json.dumps(cur[k], ensure_ascii=False)}" for k in sorted(cur.keys())]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

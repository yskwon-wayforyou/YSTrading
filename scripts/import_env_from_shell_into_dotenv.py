#!/usr/bin/env python3
"""상위 프로세스가 source 한 secrets(예: ~/.config/env_secrets.zsh) 환경을 루트 .env에 병합.

  bash -c 'set -a; source \"$HOME/.config/env_secrets.zsh\"; set +a; \\
    exec python3 scripts/import_env_from_shell_into_dotenv.py'
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

_PREFIXES = (
    "GOOGLE_",
    "OPENROUTER_",
    "TELEGRAM_",
    "DART_",
    "WEATHER_",
    "DIGEST_",
    "AST_",
    "SMTP_",
    "GMAIL_",
    "HIMALAYA_",
    "KIS_",  # .env 예시용 — 장기 저장은 볼트 권장
)


def _importable_key(key: str) -> bool:
    if key == "EMAIL":
        return True
    return any(key.startswith(p) for p in _PREFIXES)

def _unquote_blob(s: str) -> str:
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1]
    return s


def load_dotenv_map(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.is_file():
        return out
    for ln in path.read_text(encoding="utf-8").splitlines():
        t = ln.strip()
        if not t or t.startswith("#") or "=" not in t:
            continue
        k, _, v = t.partition("=")
        k = k.strip()
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", k):
            continue
        out[k] = _unquote_blob(v)
    return out


def write_dotenv(path: Path, kv: dict[str, str]) -> None:
    lines = [
        f"{k}={json.dumps(v, ensure_ascii=False)}"
        for k, v in sorted(kv.items(), key=lambda x: x[0].lower())
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    repo = Path(__file__).resolve().parents[1]
    dotenv = repo / ".env"
    merged = load_dotenv_map(dotenv)

    imported = 0
    for k, v in os.environ.items():
        if not _importable_key(k):
            continue
        if v == "":
            continue
        merged[k] = v
        imported += 1

    write_dotenv(dotenv, merged)
    print(f"Wrote {dotenv.relative_to(repo)} (+{imported} keys from shell env prefixes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""실행 초기 선택적 `.env` 로드 (외부 패키지 없음). 미설정 키만 채운다."""

from __future__ import annotations

import os
from pathlib import Path


def load_optional_dotenv(paths: list[Path]) -> None:
    for p in paths:
        expanded = p.expanduser()
        if not expanded.is_file():
            continue
        for raw in expanded.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[7:].strip()
            if "=" not in line:
                continue
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip()
            if val.startswith('"') and val.endswith('"'):
                val = val[1:-1]
            elif val.startswith("'") and val.endswith("'"):
                val = val[1:-1]
            if key and key not in os.environ:
                os.environ[key] = val


def default_dotenv_search_paths() -> list[Path]:
    return [
        Path.cwd() / ".env",
        Path.home() / ".auto_stock_trading" / ".env",
    ]

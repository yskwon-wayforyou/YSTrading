"""사용자 입력용 국내 종목 마스터.

내장 소형 목록만으로는 실사용 종목명 검색이 부족하므로, DART 회사코드 캐시가 있으면
상장사 전체에 가까운 종목명/코드 검색에 함께 사용한다.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from gui_desktop.balance_summary import normalize_domestic_symbol


@dataclass(frozen=True)
class SymbolEntry:
    code: str
    name: str
    market: str = ""
    corp_code: str = ""
    source: str = "builtin"

    def label(self) -> str:
        suffix = f" · {self.market}" if self.market else ""
        return f"{self.code} {self.name}{suffix}"


def builtin_symbol_map_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "krx_name_map.json"


def dart_corp_cache_path() -> Path:
    from kis_core.user_paths import user_data_root

    root = user_data_root()
    root.mkdir(parents=True, exist_ok=True)
    return root / "dart_corp_codes.json"


def _load_builtin_entries() -> list[SymbolEntry]:
    p = builtin_symbol_map_path()
    try:
        blob = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, TypeError):
        return []
    out: list[SymbolEntry] = []
    if isinstance(blob, list):
        for row in blob:
            if isinstance(row, (list, tuple)) and len(row) >= 2:
                code = normalize_domestic_symbol(str(row[0]).strip())
                name = str(row[1]).strip()
                if len(code) == 6 and name:
                    out.append(SymbolEntry(code=code, name=name, source="builtin"))
    return out


def _load_dart_entries() -> list[SymbolEntry]:
    p = dart_corp_cache_path()
    try:
        blob = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, TypeError):
        return []
    rows = blob.get("items") if isinstance(blob, dict) else blob
    if not isinstance(rows, list):
        return []
    out: list[SymbolEntry] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        code = normalize_domestic_symbol(str(row.get("stock_code", "")).strip())
        name = str(row.get("corp_name", "")).strip()
        corp_code = str(row.get("corp_code", "")).strip()
        if len(code) == 6 and name:
            out.append(SymbolEntry(code=code, name=name, corp_code=corp_code, source="dart"))
    return out


def load_symbol_entries() -> list[SymbolEntry]:
    """DART 캐시와 내장 목록을 합쳐 중복 코드 기준으로 반환."""

    merged: dict[str, SymbolEntry] = {}
    for entry in _load_builtin_entries():
        merged[entry.code] = entry
    for entry in _load_dart_entries():
        old = merged.get(entry.code)
        if old is None or old.source == "builtin":
            merged[entry.code] = entry
    return sorted(merged.values(), key=lambda x: (x.name, x.code))


def search_symbols(query: str, *, limit: int = 20) -> list[SymbolEntry]:
    q = query.strip()
    if not q:
        return []
    digits = "".join(c for c in q if c.isdigit())
    entries = load_symbol_entries()
    if digits:
        padded = normalize_domestic_symbol(digits)
        starts = [e for e in entries if e.code.startswith(digits) or e.code == padded]
        if starts:
            return starts[:limit]
        if len(digits) <= 6:
            return [SymbolEntry(code=padded, name="", source="numeric")]
    ql = q.lower()
    exact = [e for e in entries if e.name.lower() == ql]
    if exact:
        return exact[:limit]
    starts = [e for e in entries if e.name.lower().startswith(ql)]
    contains = [e for e in entries if ql in e.name.lower() and e not in starts]
    return (starts + contains)[:limit]


def display_label_for_code(code: str) -> str:
    c = normalize_domestic_symbol(code)
    if len(c) != 6:
        return code.strip() or "-"
    for entry in load_symbol_entries():
        if entry.code == c:
            return f"{entry.code} ({entry.name})"
    return c


def resolve_symbol(query: str) -> tuple[str, str | None]:
    q = query.strip()
    if not q:
        return "", "종목코드 또는 종목명을 입력하세요."
    digits = "".join(c for c in q if c.isdigit())
    if len(digits) >= 6:
        return normalize_domestic_symbol(digits), None
    hits = search_symbols(q, limit=8)
    if len(hits) == 1:
        return hits[0].code, None
    if len(hits) > 1:
        labels = ", ".join(h.label() for h in hits[:5])
        return "", f"여러 종목이 일치합니다. 더 정확한 이름이나 6자리 코드를 입력하세요: {labels}"
    if digits:
        return normalize_domestic_symbol(digits), None
    return "", "종목을 찾지 못했습니다. 종목명을 더 정확히 입력하거나 6자리 코드를 입력하세요."

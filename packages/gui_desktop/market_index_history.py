"""네이버 등에서 받은 코스피·코스닥 스냅샷을 시간순 샘플로 누적 — 지수 차트 추세용."""

from __future__ import annotations

from collections import deque

_MAX = 240
_store: dict[str, deque[float]] = {
    "KOSPI": deque(maxlen=_MAX),
    "KOSDAQ": deque(maxlen=_MAX),
}


def record_index_snapshot(indices: dict[str, float]) -> None:
    for code, val in indices.items():
        if code not in _store:
            continue
        try:
            v = float(val)
        except (TypeError, ValueError):
            continue
        if v > 0:
            _store[code].append(v)


def get_index_series(code: str) -> list[float]:
    d = _store.get(code)
    return list(d) if d else []

"""DART disclosure list adapter stub — P3-03 / UC-012."""

from __future__ import annotations

from typing import Any


def fetch_disclosure_stub(symbol: str, *, limit: int = 5) -> list[dict[str, Any]]:
    if limit <= 0:
        return []
    return [
        {
            "symbol": symbol,
            "title": "정기공시 (샘플)",
            "rcept_dt": "20260601",
            "source": "DART-LIST",
        }
        for _ in range(min(limit, 1))
    ]

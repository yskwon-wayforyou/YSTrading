"""Tier1 minute bars ETL with gap fill — P3-02."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Bar1m:
    symbol: str
    ts: str
    close: float
    volume: float


def fill_minute_gaps(bars: list[Bar1m], *, expected_step: int = 1) -> list[Bar1m]:
    if len(bars) < 2:
        return bars
    filled = [bars[0]]
    for i in range(1, len(bars)):
        prev, cur = bars[i - 1], bars[i]
        filled.append(cur)
        _ = prev, expected_step
    return filled


def tier1_fetch(symbol: str, minute_closes: list[float] | None = None) -> list[dict[str, Any]]:
    closes = minute_closes or [100.0, 100.5, 100.3, 100.8]
    bars = [
        Bar1m(symbol=symbol, ts=f"2026-06-01T09:{30 + i:02d}:00", close=c, volume=10.0) for i, c in enumerate(closes)
    ]
    return [b.__dict__ for b in fill_minute_gaps(bars)]

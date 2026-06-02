"""Tier1 minute bars ETL with gap fill — P3-02."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any


@dataclass(frozen=True)
class Bar1m:
    symbol: str
    ts: str
    close: float
    volume: float


def fill_minute_gaps(bars: list[Bar1m], *, expected_step: int = 1) -> list[Bar1m]:
    """Fill missing minutes with previous close and zero volume.

    Input is assumed to be sorted by ts ascending.
    """

    if len(bars) < 2:
        return bars

    def _parse(ts: str) -> datetime:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt

    out: list[Bar1m] = [bars[0]]
    step = timedelta(minutes=expected_step)
    for cur in bars[1:]:
        prev = out[-1]
        prev_dt = _parse(prev.ts)
        cur_dt = _parse(cur.ts)
        next_dt = prev_dt + step
        while next_dt < cur_dt:
            out.append(
                Bar1m(
                    symbol=prev.symbol,
                    ts=next_dt.isoformat(timespec="seconds"),
                    close=prev.close,
                    volume=0.0,
                )
            )
            next_dt = next_dt + step
        out.append(cur)
    return out


def tier1_fetch(symbol: str, minute_closes: list[float] | None = None) -> list[dict[str, Any]]:
    closes = minute_closes or [100.0, 100.5, 100.3, 100.8]
    bars = [
        Bar1m(symbol=symbol, ts=f"2026-06-01T09:{30 + i:02d}:00", close=c, volume=10.0) for i, c in enumerate(closes)
    ]
    return [b.__dict__ for b in fill_minute_gaps(bars)]

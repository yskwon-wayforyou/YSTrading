"""In-memory market snapshot cache with staleness — QS-013."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class CachedSnapshot(Generic[T]):
    value: T
    as_of_monotonic: float


class MarketSnapshotCache(Generic[T]):
    def __init__(self, *, stale_after_sec: float = 5.0) -> None:
        self._stale_after_sec = stale_after_sec
        self._snapshots: dict[str, CachedSnapshot[T]] = {}

    def put(self, symbol: str, value: T, *, as_of: float | None = None) -> None:
        self._snapshots[symbol] = CachedSnapshot(value=value, as_of_monotonic=as_of or time.monotonic())

    def get(self, symbol: str) -> T | None:
        snap = self._snapshots.get(symbol)
        return None if snap is None else snap.value

    def age_sec(self, symbol: str) -> float | None:
        snap = self._snapshots.get(symbol)
        if snap is None:
            return None
        return time.monotonic() - snap.as_of_monotonic

    def is_stale(self, symbol: str) -> bool:
        age = self.age_sec(symbol)
        if age is None:
            return True
        return age > self._stale_after_sec

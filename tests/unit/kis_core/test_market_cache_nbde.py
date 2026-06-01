"""NBDE tests for MarketSnapshotCache."""

from __future__ import annotations

import time

import pytest

from kis_core.market_cache import MarketSnapshotCache


@pytest.mark.unit
class TestMarketCacheNormal:
    def test_put_get_roundtrip(self) -> None:
        cache: MarketSnapshotCache[dict] = MarketSnapshotCache()
        cache.put("005930", {"price": 70000})
        assert cache.get("005930") == {"price": 70000}


@pytest.mark.unit
class TestMarketCacheBoundary:
    def test_not_stale_at_threshold(self) -> None:
        cache: MarketSnapshotCache[int] = MarketSnapshotCache(stale_after_sec=1.0)
        now = time.monotonic()
        cache.put("000660", 1, as_of=now)
        assert cache.is_stale("000660") is False


@pytest.mark.unit
class TestMarketCacheAbnormal:
    def test_missing_symbol_is_stale(self) -> None:
        cache: MarketSnapshotCache[int] = MarketSnapshotCache()
        assert cache.is_stale("NONE") is True
        assert cache.get("NONE") is None


@pytest.mark.unit
class TestMarketCacheExceptional:
    def test_stale_after_sleep(self) -> None:
        cache: MarketSnapshotCache[str] = MarketSnapshotCache(stale_after_sec=0.02)
        cache.put("035420", "ok")
        time.sleep(0.03)
        assert cache.is_stale("035420") is True

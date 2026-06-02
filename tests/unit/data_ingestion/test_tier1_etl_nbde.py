"""NBDE tests for Tier1 minute ETL gap fill — P3-02 / DAT-003."""

from __future__ import annotations

import pytest

from data_ingestion.tier1_etl import Bar1m, fill_minute_gaps


@pytest.mark.unit
class TestTier1Normal:
    def test_no_gap_keeps_length(self) -> None:
        bars = [
            Bar1m(symbol="005930", ts="2026-06-01T09:30:00+00:00", close=1.0, volume=10.0),
            Bar1m(symbol="005930", ts="2026-06-01T09:31:00+00:00", close=1.1, volume=10.0),
        ]
        out = fill_minute_gaps(bars)
        assert len(out) == 2


@pytest.mark.unit
class TestTier1Boundary:
    def test_fills_one_missing_minute(self) -> None:
        bars = [
            Bar1m(symbol="005930", ts="2026-06-01T09:30:00+00:00", close=1.0, volume=10.0),
            Bar1m(symbol="005930", ts="2026-06-01T09:32:00+00:00", close=1.2, volume=10.0),
        ]
        out = fill_minute_gaps(bars)
        assert len(out) == 3
        assert out[1].ts.startswith("2026-06-01T09:31:00")
        assert out[1].close == 1.0
        assert out[1].volume == 0.0


@pytest.mark.unit
class TestTier1Abnormal:
    def test_single_bar_returns_as_is(self) -> None:
        bars = [Bar1m(symbol="x", ts="2026-06-01T00:00:00+00:00", close=0.0, volume=0.0)]
        assert fill_minute_gaps(bars) == bars


@pytest.mark.unit
class TestTier1Exceptional:
    def test_naive_ts_assumed_utc(self) -> None:
        bars = [
            Bar1m(symbol="x", ts="2026-06-01T09:30:00", close=1.0, volume=1.0),
            Bar1m(symbol="x", ts="2026-06-01T09:32:00", close=1.0, volume=1.0),
        ]
        out = fill_minute_gaps(bars)
        assert len(out) == 3


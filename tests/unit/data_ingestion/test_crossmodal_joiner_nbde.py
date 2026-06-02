"""NBDE tests for CrossmodalJoiner — P3-04 / DAT-003 §5."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from data_ingestion.crossmodal_joiner import CrossmodalJoiner


@pytest.mark.unit
class TestCrossmodalNormal:
    def test_join_sets_timezone(self) -> None:
        j = CrossmodalJoiner()
        ts = datetime(2026, 6, 2, 0, 0, 0)  # naive
        dto = j.join("005930", ts, ohlc_ret=0.1, news_sentiment=0.2, tier="X")
        assert dto.symbol == "005930"
        assert dto.ts.tzinfo is not None
        assert dto.ohlc_ret == 0.1
        assert dto.news_sentiment == 0.2
        assert dto.tier == "X"


@pytest.mark.unit
class TestCrossmodalBoundary:
    def test_join_accepts_aware_ts(self) -> None:
        j = CrossmodalJoiner()
        ts = datetime(2026, 6, 2, 0, 0, 0, tzinfo=timezone.utc)
        dto = j.join("005930", ts)
        assert dto.ts.tzinfo is not None


@pytest.mark.unit
class TestCrossmodalAbnormal:
    def test_symbol_passthrough(self) -> None:
        j = CrossmodalJoiner()
        dto = j.join("X", datetime.now(timezone.utc))
        assert dto.symbol == "X"


@pytest.mark.unit
class TestCrossmodalExceptional:
    def test_negative_window_allowed(self) -> None:
        j = CrossmodalJoiner(join_window_sec=-1.0)
        dto = j.join("005930", datetime.now(timezone.utc))
        assert dto.symbol == "005930"


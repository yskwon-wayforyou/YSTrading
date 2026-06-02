"""NBDE tests for DaytradeHeuristic and LongtermScorer — UC-004/UC-005."""

from __future__ import annotations

import pytest

from trading_modes.daytrade.heuristic import DaytradeHeuristic
from trading_modes.longterm.scorer import LongtermScorer


@pytest.mark.unit
class TestDaytradeNormal:
    def test_suggest_returns_one_suggestion(self) -> None:
        h = DaytradeHeuristic(min_bars=5)
        closes = [100, 101, 102, 103, 104]
        out = h.suggest("005930", closes)
        assert len(out) == 1
        assert out[0].symbol == "005930"


@pytest.mark.unit
class TestDaytradeBoundary:
    def test_insufficient_bars_empty(self) -> None:
        h = DaytradeHeuristic(min_bars=5)
        assert h.suggest("005930", [1, 2, 3, 4]) == []


@pytest.mark.unit
class TestDaytradeAbnormal:
    def test_flat_series_returns_flat_or_mean_revert(self) -> None:
        h = DaytradeHeuristic(min_bars=5)
        out = h.suggest("005930", [100, 100, 100, 100, 100])
        assert out
        assert out[0].pattern in ("flat", "mean_revert")


@pytest.mark.unit
class TestDaytradeExceptional:
    def test_handles_zero_base_price(self) -> None:
        h = DaytradeHeuristic(min_bars=5)
        out = h.suggest("005930", [0, 0, 0, 0, 0])
        assert out == [] or out[0].score >= 0


@pytest.mark.unit
class TestLongtermNormal:
    def test_scores_and_sorts(self) -> None:
        s = LongtermScorer()
        ranks = s.score(
            [
                {"symbol": "A", "closes": [1, 1, 1, 1, 2]},
                {"symbol": "B", "closes": [1, 1, 1, 1, 1]},
            ]
        )
        assert ranks
        assert ranks[0].score >= ranks[-1].score


@pytest.mark.unit
class TestLongtermBoundary:
    def test_ignores_short_history(self) -> None:
        s = LongtermScorer()
        assert s.score([{"symbol": "A", "closes": [1, 2, 3, 4]}]) == []


@pytest.mark.unit
class TestLongtermAbnormal:
    def test_ignores_missing_symbol(self) -> None:
        s = LongtermScorer()
        assert s.score([{"closes": [1, 2, 3, 4, 5]}]) == []


@pytest.mark.unit
class TestLongtermExceptional:
    def test_handles_non_numeric_closes(self) -> None:
        s = LongtermScorer()
        # Coerce failures should bubble as TypeError; we accept raising as signal of bad input.
        with pytest.raises(Exception):
            s.score([{"symbol": "A", "closes": ["x", "y", "z", "w", "v"]}])


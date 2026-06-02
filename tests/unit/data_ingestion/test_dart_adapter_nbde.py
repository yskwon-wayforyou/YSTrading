"""NBDE tests for DART adapter stub — P3-03 / UC-012."""

from __future__ import annotations

import pytest

from data_ingestion.dart_adapter import fetch_disclosure_stub


@pytest.mark.unit
class TestDartNormal:
    def test_fetch_returns_rows(self) -> None:
        rows = fetch_disclosure_stub("005930", limit=5)
        assert rows
        assert rows[0]["symbol"] == "005930"


@pytest.mark.unit
class TestDartBoundary:
    def test_limit_zero_returns_empty(self) -> None:
        assert fetch_disclosure_stub("005930", limit=0) == []


@pytest.mark.unit
class TestDartAbnormal:
    def test_symbol_passthrough(self) -> None:
        rows = fetch_disclosure_stub("X", limit=1)
        assert rows[0]["symbol"] == "X"


@pytest.mark.unit
class TestDartExceptional:
    def test_negative_limit_returns_empty(self) -> None:
        assert fetch_disclosure_stub("005930", limit=-1) == []


"""NBDE — data_ingestion tier ETL."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from data_ingestion.crossmodal_joiner import CrossmodalJoiner
from data_ingestion.registry import DataSourceRegistry
from data_ingestion.tier0_etl import tier0_fetch
from data_ingestion.tier1_etl import tier1_fetch


@pytest.mark.unit
class TestTier0Normal:
    def test_fetch_bars(self) -> None:
        rows = tier0_fetch("005930")
        assert rows and rows[0]["symbol"] == "005930"


@pytest.mark.unit
class TestTier1Boundary:
    def test_minute_rows(self) -> None:
        rows = tier1_fetch("005930", minute_closes=[100.0, 100.1])
        assert len(rows) >= 2


@pytest.mark.unit
class TestRegistryAbnormal:
    def test_unknown_source(self) -> None:
        reg = DataSourceRegistry()
        with pytest.raises(KeyError):
            reg.fetch("MISSING")


@pytest.mark.unit
class TestCrossmodalExceptional:
    def test_join_defaults(self) -> None:
        j = CrossmodalJoiner()
        f = j.join("005930", datetime(2026, 6, 1, tzinfo=timezone.utc))
        assert f.symbol == "005930"

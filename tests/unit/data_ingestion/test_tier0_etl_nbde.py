"""NBDE tests for Tier0 daily ETL — P3-01 / DAT-003."""

from __future__ import annotations

from pathlib import Path

import pytest

from data_ingestion.tier0_etl import Bar1d, bars_from_closes, default_bars_1d_dir, load_tier0_csv, persist_bars_1d


@pytest.mark.unit
class TestTier0Normal:
    def test_bars_from_closes_shape(self) -> None:
        bars = bars_from_closes("005930", [1.0, 2.0])
        assert len(bars) == 2
        assert bars[0].symbol == "005930"

    def test_persist_fallback_csv_writes(self, tmp_path: Path) -> None:
        bars = [Bar1d(symbol="005930", date="2026-01-01", open=1, high=1, low=1, close=1, volume=1)]
        out = persist_bars_1d(bars, tmp_path / "bars")
        assert out.exists()


@pytest.mark.unit
class TestTier0Boundary:
    def test_default_dir_is_under_artifacts(self) -> None:
        p = default_bars_1d_dir("000660", repo_root=Path("/tmp/repo"))
        assert str(p).endswith("/artifacts/datasets/bars_1d/000660")


@pytest.mark.unit
class TestTier0Abnormal:
    def test_load_csv_missing_file_raises(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            load_tier0_csv(tmp_path / "no.csv")


@pytest.mark.unit
class TestTier0Exceptional:
    def test_load_csv_invalid_numbers_raises(self, tmp_path: Path) -> None:
        p = tmp_path / "bad.csv"
        p.write_text("symbol,date,open,high,low,close,volume\n005930,2026-01-01,x,1,1,1,1\n", encoding="utf-8")
        with pytest.raises(ValueError):
            load_tier0_csv(p)


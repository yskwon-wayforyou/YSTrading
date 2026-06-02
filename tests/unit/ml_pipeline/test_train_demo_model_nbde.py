"""NBDE tests for train_demo_model artifacts — P4-02/03 support."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ml_pipeline.train_demo_model import train_demo


@pytest.mark.unit
class TestTrainDemoNormal:
    def test_writes_expected_files(self, tmp_path: Path) -> None:
        meta = train_demo(out_dir=tmp_path, seed=0)
        assert (tmp_path / "model.joblib").is_file()
        assert (tmp_path / "meta.json").is_file()
        assert (tmp_path / "seed_closes.json").is_file()
        assert meta["train_rows"] > 10


@pytest.mark.unit
class TestTrainDemoBoundary:
    def test_seed_affects_output(self, tmp_path: Path) -> None:
        a = train_demo(out_dir=tmp_path / "a", seed=0)
        b = train_demo(out_dir=tmp_path / "b", seed=1)
        assert a["random_state"] != b["random_state"]


@pytest.mark.unit
class TestTrainDemoAbnormal:
    def test_meta_json_is_valid(self, tmp_path: Path) -> None:
        train_demo(out_dir=tmp_path, seed=0)
        meta = json.loads((tmp_path / "meta.json").read_text(encoding="utf-8"))
        assert "acc_val" in meta


@pytest.mark.unit
class TestTrainDemoExceptional:
    def test_works_with_none_seed(self, tmp_path: Path) -> None:
        # API allows None -> treated as 0
        meta = train_demo(out_dir=tmp_path, seed=None)
        assert meta["random_state"] == 0


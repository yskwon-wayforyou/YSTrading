"""NBDE — M4 ml_pipeline modules."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pytest

from ml_pipeline.backtest_gates import BacktestMetrics, evaluate_gates
from ml_pipeline.feature_snapshotter import FeatureSnapshotter
from ml_pipeline.inference_engine import RnnInferenceEngine
from ml_pipeline.sequences import build_sequences


@pytest.mark.unit
class TestM4Normal:
    def test_snapshot_and_inference(self) -> None:
        snap = FeatureSnapshotter().capture(
            "005930",
            datetime.now(timezone.utc),
            {"closes": [100, 101, 102, 103, 104, 105] * 5, "label": 1},
        )
        assert "ret_1" in snap.features
        prop = RnnInferenceEngine().propose_action({"closes": [100, 101, 102, 103, 104, 105] * 5})
        assert prop.side in ("BUY", "SELL", "HOLD")


@pytest.mark.unit
class TestM4Boundary:
    def test_backtest_gates_edge(self) -> None:
        m = BacktestMetrics(sharpe=0.0, max_drawdown=0.25, hit_rate=0.45)
        g = evaluate_gates(m)
        assert g["BT-03_hit_rate"]


@pytest.mark.unit
class TestM4Abnormal:
    def test_sequences_too_short(self) -> None:
        with pytest.raises(ValueError):
            build_sequences([100.0, 101.0])


@pytest.mark.unit
class TestM4Exceptional:
    def test_train_rnn_smoke(self, tmp_path: Path) -> None:
        pytest.importorskip("sklearn")
        from ml_pipeline.train_rnn_personal import train_rnn_personal

        closes = [100 + (i % 3) for i in range(80)]
        meta = train_rnn_personal(closes, tmp_path, epochs=1)
        assert meta["rows"] >= 1

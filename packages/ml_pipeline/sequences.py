"""Build training sequences — P4-02."""

from __future__ import annotations

from typing import Any

import numpy as np

from ml_pipeline.feature_eng import compute_features


def build_sequences(closes: list[float], *, window: int = 20) -> tuple[np.ndarray, np.ndarray]:
    x, y = compute_features(closes)
    if len(x) < window:
        raise ValueError("not enough rows for window")
    seq_x = []
    seq_y = []
    for i in range(window, len(x)):
        seq_x.append(x[i - window : i].flatten())
        seq_y.append(y[i])
    return np.asarray(seq_x, dtype=np.float32), np.asarray(seq_y, dtype=np.int64)


def export_training_rows(examples: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"symbol": e["symbol"], "features": e.get("features", {}), "label": e.get("label")} for e in examples]

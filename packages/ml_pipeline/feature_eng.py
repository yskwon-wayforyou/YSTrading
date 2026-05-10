"""OHLCV-derived tabular features for the demo directional classifier."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np


def compute_features(close: Iterable[float]) -> tuple[np.ndarray, np.ndarray]:
    """Build supervised rows from close series. Labels: next close up (1) / down or equal (0)."""
    c = np.asarray(list(close), dtype=float)
    window = 20
    if len(c) < window + 2:
        raise ValueError(f"need at least {window + 2} bars")

    rows = []
    labels = []
    for i in range(window, len(c) - 1):
        w = c[i - window : i]
        last = w[-1]
        ret_short = (w[-1] - w[-5]) / max(abs(w[-5]), 1e-9) if window >= 5 else 0.0
        ret_long = (w[-1] - w[0]) / max(abs(w[0]), 1e-9)
        vol = float(np.std(w) / max(abs(last), 1e-9))

        rows.append([ret_short, ret_long, vol])
        labels.append(int(c[i + 1] > c[i]))

    x = np.asarray(rows, dtype=np.float32)
    y = np.asarray(labels, dtype=np.int64)
    mask = ~(np.isnan(x).any(axis=1) | np.isinf(x).any(axis=1))
    return x[mask], y[mask]


def summarize_last_row(close: Iterable[float]) -> np.ndarray:
    """Feature vector aligned with compute_features windows (single row)."""
    x, _ = compute_features(close)
    return x[-1:]

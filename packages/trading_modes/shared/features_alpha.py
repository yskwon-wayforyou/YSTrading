"""Shared alpha-style features — P3-07 feature parity."""

from __future__ import annotations

from collections.abc import Iterable


def alpha_features(closes: Iterable[float]) -> dict[str, float]:
    c = list(closes)
    if len(c) < 2:
        return {"ret_1": 0.0, "vol": 0.0}
    ret_1 = (c[-1] - c[-2]) / max(abs(c[-2]), 1e-9)
    window = c[-20:] if len(c) >= 20 else c
    mean = sum(window) / len(window)
    vol = (sum((x - mean) ** 2 for x in window) / len(window)) ** 0.5
    return {"ret_1": ret_1, "vol": vol / max(abs(c[-1]), 1e-9)}


def alpha_score(closes: Iterable[float]) -> float:
    f = alpha_features(closes)
    return max(0.0, min(1.0, 0.5 + f["ret_1"] * 5 - f["vol"]))

"""Backtest quality gates — P4-06 / OPS-005."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BacktestMetrics:
    sharpe: float
    max_drawdown: float
    hit_rate: float


def evaluate_gates(metrics: BacktestMetrics) -> dict[str, bool]:
    return {
        "BT-01_sharpe": metrics.sharpe >= 0.0,
        "BT-02_drawdown": metrics.max_drawdown <= 0.25,
        "BT-03_hit_rate": metrics.hit_rate >= 0.45,
    }

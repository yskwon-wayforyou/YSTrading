"""Daytrade pattern heuristic — UC-004."""

from __future__ import annotations

from dataclasses import dataclass

from trading_modes.domain.dtos import DaySuggestionDTO


@dataclass
class DaytradeHeuristic:
    min_bars: int = 10

    def suggest(self, symbol: str, closes: list[float]) -> list[DaySuggestionDTO]:
        if len(closes) < self.min_bars:
            return []
        w = closes[-self.min_bars :]
        momentum = (w[-1] - w[0]) / max(abs(w[0]), 1e-9)
        vol = max(w) - min(w)
        pattern = "breakout_up" if momentum > 0.01 else "mean_revert" if vol > 0 else "flat"
        score = min(1.0, abs(momentum) * 10)
        return [
            DaySuggestionDTO(
                symbol=symbol,
                pattern=pattern,
                score=round(score, 4),
                rationale=f"momentum={momentum:.4f}",
            )
        ]

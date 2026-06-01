"""Long-term rank scorer — UC-005."""

from __future__ import annotations

from dataclasses import dataclass

from trading_modes.domain.dtos import LongRankDTO
from trading_modes.shared.features_alpha import alpha_score


@dataclass
class LongtermScorer:
    def score(self, universe: list[dict]) -> list[LongRankDTO]:
        """universe items: {symbol, closes: list[float]}."""
        ranks: list[LongRankDTO] = []
        for item in universe:
            symbol = str(item.get("symbol", ""))
            closes = item.get("closes") or []
            if not symbol or len(closes) < 5:
                continue
            s = alpha_score(list(closes))
            ranks.append(LongRankDTO(symbol=symbol, score=round(s, 4)))
        ranks.sort(key=lambda r: r.score, reverse=True)
        return ranks

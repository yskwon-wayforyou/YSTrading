"""Cross-modal feature join — P3-04 / DAT-003 §5."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from trading_modes.domain.dtos import CrossmodalFeaturesDTO


@dataclass
class CrossmodalJoiner:
    join_window_sec: float = 300.0

    def join(
        self,
        symbol: str,
        ts: datetime,
        *,
        ohlc_ret: float = 0.0,
        news_sentiment: float = 0.0,
        tier: str = "0",
    ) -> CrossmodalFeaturesDTO:
        _ = self.join_window_sec
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        return CrossmodalFeaturesDTO(
            symbol=symbol,
            ts=ts,
            ohlc_ret=ohlc_ret,
            news_sentiment=news_sentiment,
            tier=tier,
        )

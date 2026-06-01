"""Feature snapshot capture for training — P4-01 / UC-007."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from trading_modes.domain.dtos import TrainingExample
from trading_modes.shared.features_alpha import alpha_features


@dataclass
class FeatureSnapshotter:
    def capture(self, symbol: str, ts: datetime, event: dict[str, Any]) -> TrainingExample:
        closes = event.get("closes") or []
        feats = alpha_features(closes) if closes else {"ret_1": 0.0, "vol": 0.0}
        label = event.get("label")
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        return TrainingExample(symbol=symbol, ts=ts, features=feats, label=label)

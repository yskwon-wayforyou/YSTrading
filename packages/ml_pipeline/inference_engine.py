"""RNN inference engine implementing InferencePort shape — P4-05."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from trading_modes.domain.dtos import ActionProposalDTO
from trading_modes.shared.features_alpha import alpha_score


@dataclass
class RnnInferenceEngine:
    model_path: Path | None = None
    model_version: str = "rnn-v0"

    def propose_action(self, ctx: dict[str, Any]) -> ActionProposalDTO:
        closes = ctx.get("closes") or []
        score = alpha_score(closes) if closes else 0.5
        side: str = "BUY" if score >= 0.55 else "SELL" if score <= 0.45 else "HOLD"
        return ActionProposalDTO(
            side=side,  # type: ignore[arg-type]
            confidence=abs(score - 0.5) * 2,
            model_version=self.model_version,
            rationale={"alpha_score": score},
        )

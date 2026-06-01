"""Shared DTOs for trading_modes ports — DAT-003 aligned subset."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal
from uuid import UUID, uuid4


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class MarketSnapshotDTO:
    symbol: str
    last_price: float
    as_of: datetime
    tier: str = "A"
    source: Literal["WS", "REST"] = "REST"


@dataclass(frozen=True)
class SubmitOrderCommand:
    symbol: str
    side: Literal["BUY", "SELL"]
    qty: int
    price: int
    order_type: str = "LIMIT"
    profile: str = "paper"
    correlation_id: str = ""
    client_order_id: str = ""


@dataclass
class OrderResultDTO:
    success: bool
    client_order_id: str = ""
    message: str = ""
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class OrderFormDTO:
    symbol: str
    side: Literal["BUY", "SELL"]
    qty: int
    price: int
    profile: str = "paper"


@dataclass
class UiResultDTO:
    success: bool
    validation_errors: list[str] = field(default_factory=list)
    correlation_short: str = ""
    order: OrderResultDTO | None = None


@dataclass(frozen=True)
class ActionProposalDTO:
    side: Literal["BUY", "SELL", "HOLD"]
    confidence: float
    model_version: str
    rationale: dict[str, Any] = field(default_factory=dict)


@dataclass
class ApprovalDTO:
    request_id: UUID
    proposal: ActionProposalDTO
    status: str
    created_at: datetime = field(default_factory=_utc_now)
    expires_at: datetime | None = None


@dataclass(frozen=True)
class ModeActionDTO:
    action: str
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class ModeActionResultDTO:
    ok: bool
    message: str = ""
    data: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ParsedTradeIntentDTO:
    intent_id: UUID
    symbol: str
    side: Literal["BUY", "SELL"]
    qty: int
    price: int | None = None


@dataclass
class ParseResultDTO:
    intent: ParsedTradeIntentDTO | None = None
    requires_clarification: bool = False
    clarification: str | None = None
    requires_confirm: bool = True
    candidates: list[str] = field(default_factory=list)


@dataclass
class DaySuggestionDTO:
    symbol: str
    pattern: str
    score: float
    rationale: str = ""


@dataclass
class LongRankDTO:
    symbol: str
    score: float
    horizon_days: int = 90


@dataclass
class CrossmodalFeaturesDTO:
    symbol: str
    ts: datetime
    ohlc_ret: float = 0.0
    news_sentiment: float = 0.0
    tier: str = "0"


@dataclass
class TrainingExample:
    symbol: str
    ts: datetime
    features: dict[str, float]
    label: int | None = None


def new_correlation_id() -> str:
    return str(uuid4())

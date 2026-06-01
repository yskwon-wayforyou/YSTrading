"""Pre-trade risk rules — UC-011, ARC-004."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Set

from kis_core.circuit_breaker import CircuitBreaker, CircuitOpenError, CircuitState
from kis_core.config import ProfileKind


class RiskDecision(str, Enum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    CONFIRM = "CONFIRM"


@dataclass(frozen=True)
class RiskResult:
    decision: RiskDecision
    rule_id: str | None = None
    reason: str | None = None


class RiskDenyError(RuntimeError):
    def __init__(self, rule_id: str, reason: str) -> None:
        super().__init__(f"{rule_id}: {reason}")
        self.rule_id = rule_id
        self.reason = reason


@dataclass
class OrderRiskContext:
    profile_kind: ProfileKind
    client_order_id: str
    quote_age_sec: float | None
    live_trading_enabled: bool = True
    paper_url_mismatch: bool = False


@dataclass
class RiskGuard:
    stale_quote_sec: float = 5.0
    circuit_breaker: CircuitBreaker | None = None
    _seen_order_ids: Set[str] = field(default_factory=set)

    def evaluate(self, ctx: OrderRiskContext) -> RiskResult:
        if ctx.paper_url_mismatch:
            return RiskResult(RiskDecision.DENY, "RG-02", "paper/live URL mismatch")

        if ctx.profile_kind == ProfileKind.LIVE and not ctx.live_trading_enabled:
            return RiskResult(RiskDecision.DENY, "RG-06", "live trading disabled")

        cb = self.circuit_breaker
        if cb is not None:
            if cb.state == CircuitState.OPEN:
                return RiskResult(RiskDecision.DENY, "RG-09", "kis circuit open")
            try:
                cb.allow_request()
            except CircuitOpenError:
                return RiskResult(RiskDecision.DENY, "RG-09", "kis circuit open")

        if ctx.client_order_id in self._seen_order_ids:
            return RiskResult(RiskDecision.DENY, "RG-08", "duplicate client_order_id")

        if ctx.profile_kind == ProfileKind.LIVE and ctx.quote_age_sec is not None:
            if ctx.quote_age_sec > self.stale_quote_sec:
                return RiskResult(RiskDecision.DENY, "RG-07", "stale quote")

        self._seen_order_ids.add(ctx.client_order_id)
        return RiskResult(RiskDecision.ALLOW)

    def assert_allow(self, ctx: OrderRiskContext) -> None:
        result = self.evaluate(ctx)
        if result.decision != RiskDecision.ALLOW:
            raise RiskDenyError(result.rule_id or "RG-?", result.reason or "denied")

"""NBDE tests for RiskGuard — UC-011."""

from __future__ import annotations

import time

import pytest

from kis_core.circuit_breaker import CircuitBreaker, CircuitOpenError
from kis_core.config import ProfileKind
from kis_core.risk_guard import (
    OrderRiskContext,
    RiskDecision,
    RiskDenyError,
    RiskGuard,
)


@pytest.mark.unit
class TestRiskGuardNormal:
    def test_paper_order_allowed(self) -> None:
        rg = RiskGuard()
        ctx = OrderRiskContext(
            profile_kind=ProfileKind.PAPER,
            client_order_id="cid-1",
            quote_age_sec=1.0,
            live_trading_enabled=True,
        )
        assert rg.evaluate(ctx).decision == RiskDecision.ALLOW


@pytest.mark.unit
class TestRiskGuardBoundary:
    def test_live_stale_quote_over_five_seconds_denied(self) -> None:
        rg = RiskGuard(stale_quote_sec=5.0)
        ctx = OrderRiskContext(
            profile_kind=ProfileKind.LIVE,
            client_order_id="cid-2",
            quote_age_sec=5.01,
            live_trading_enabled=True,
        )
        result = rg.evaluate(ctx)
        assert result.decision == RiskDecision.DENY
        assert result.rule_id == "RG-07"


@pytest.mark.unit
class TestRiskGuardAbnormal:
    def test_duplicate_client_order_id_denied(self) -> None:
        rg = RiskGuard()
        ctx = OrderRiskContext(
            profile_kind=ProfileKind.PAPER,
            client_order_id="dup",
            quote_age_sec=0.5,
            live_trading_enabled=True,
        )
        assert rg.evaluate(ctx).decision == RiskDecision.ALLOW
        result = rg.evaluate(ctx)
        assert result.decision == RiskDecision.DENY
        assert result.rule_id == "RG-08"

    def test_live_disabled_denied(self) -> None:
        rg = RiskGuard()
        ctx = OrderRiskContext(
            profile_kind=ProfileKind.LIVE,
            client_order_id="cid-3",
            quote_age_sec=1.0,
            live_trading_enabled=False,
        )
        assert rg.evaluate(ctx).rule_id == "RG-06"


@pytest.mark.unit
class TestRiskGuardExceptional:
    def test_circuit_open_denied(self) -> None:
        cb = CircuitBreaker(failure_threshold=1)
        cb.record_failure()
        rg = RiskGuard(circuit_breaker=cb)
        ctx = OrderRiskContext(
            profile_kind=ProfileKind.PAPER,
            client_order_id="cid-4",
            quote_age_sec=0.1,
            live_trading_enabled=True,
        )
        with pytest.raises(CircuitOpenError):
            cb.allow_request()
        result = rg.evaluate(ctx)
        assert result.rule_id == "RG-09"

    def test_assert_allow_raises(self) -> None:
        rg = RiskGuard()
        ctx = OrderRiskContext(
            profile_kind=ProfileKind.LIVE,
            client_order_id="x",
            quote_age_sec=100.0,
            live_trading_enabled=True,
        )
        with pytest.raises(RiskDenyError):
            rg.assert_allow(ctx)

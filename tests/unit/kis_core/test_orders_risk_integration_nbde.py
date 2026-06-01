"""OrderService + RiskGuard integration — UC-002 / UC-011."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from kis_core.config import ProfileKind
from kis_core.errors import ValidationError
from kis_core.risk_guard import OrderRiskContext, RiskGuard, RiskDenyError
from kis_core.services.order import OrderSide, StockOrderIntent
from kis_core.services.orders import OrderService


@pytest.mark.unit
class TestOrdersRiskNormal:
    @pytest.mark.asyncio
    async def test_place_with_allow_context_calls_client(self) -> None:
        client = MagicMock()
        client.profile.kind = ProfileKind.PAPER
        client.post_json = AsyncMock(return_value={"rt_cd": "0"})
        svc = OrderService(client=client)
        rg = RiskGuard()
        ctx = OrderRiskContext(
            profile_kind=ProfileKind.PAPER,
            client_order_id="ok-1",
            quote_age_sec=0.5,
        )
        intent = StockOrderIntent(symbol="005930", quantity=1, limit_price=70000)
        await svc.place_cash_limit(intent, OrderSide.BUY, tr_buy="T", tr_sell="T", risk_guard=rg, risk_context=ctx)
        client.post_json.assert_awaited_once()


@pytest.mark.unit
class TestOrdersRiskBoundary:
    pass


@pytest.mark.unit
class TestOrdersRiskAbnormal:
    @pytest.mark.asyncio
    async def test_risk_deny_skips_kis_call(self) -> None:
        client = MagicMock()
        client.profile.kind = ProfileKind.LIVE
        client.post_json = AsyncMock()
        svc = OrderService(client=client)
        rg = RiskGuard()
        ctx = OrderRiskContext(
            profile_kind=ProfileKind.LIVE,
            client_order_id="deny-1",
            quote_age_sec=99.0,
            live_trading_enabled=True,
        )
        intent = StockOrderIntent(symbol="005930", quantity=1, limit_price=70000)
        with pytest.raises(RiskDenyError):
            await svc.place_cash_limit(
                intent,
                OrderSide.BUY,
                tr_buy="T",
                tr_sell="T",
                risk_guard=rg,
                risk_context=ctx,
            )
        client.post_json.assert_not_called()


@pytest.mark.unit
class TestOrdersRiskExceptional:
    def test_invalid_intent_rejected_at_dataclass(self) -> None:
        with pytest.raises(ValidationError):
            StockOrderIntent(symbol="005930", quantity=1, limit_price=0)

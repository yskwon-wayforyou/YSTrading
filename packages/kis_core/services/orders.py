from __future__ import annotations

from collections.abc import Awaitable
from dataclasses import dataclass
from typing import Any, Callable

from kis_core.client import KisHttpClient
from kis_core.config import ProfileKind
from kis_core.errors import ValidationError as KISValidationError
from kis_core.risk_guard import OrderRiskContext, RiskGuard
from kis_core.services.order import OrderSide, StockOrderIntent

LiveConfirmFn = Callable[[StockOrderIntent, OrderSide], Awaitable[bool]]


@dataclass
class OrderService:
    client: KisHttpClient

    async def place_cash_limit(
        self,
        intent: StockOrderIntent,
        side: OrderSide,
        *,
        tr_buy: str,
        tr_sell: str,
        live_confirm: LiveConfirmFn | None = None,
        cano: str = "",
        acnt_prdt_cd: str = "",
        risk_guard: RiskGuard | None = None,
        risk_context: OrderRiskContext | None = None,
    ) -> dict[str, Any]:
        if intent.quantity <= 0 or intent.limit_price <= 0:
            raise KISValidationError("quantity and limit_price must be positive")

        if risk_guard is not None and risk_context is not None:
            risk_guard.assert_allow(risk_context)

        profile = self.client.profile
        if profile.kind == ProfileKind.LIVE:
            if live_confirm is None or not await live_confirm(intent, side):
                raise KISValidationError("live order cancelled by confirmation gate")

        tr_id = tr_buy if side == OrderSide.BUY else tr_sell
        body = self._minimal_domestic_body(intent, side, cano=cano.strip(), acnt_prdt_cd=acnt_prdt_cd.strip())
        path = "/uapi/domestic-stock/v1/trading/order-cash"
        return await self.client.post_json(path, tr_id=tr_id, body=body)

    def _minimal_domestic_body(
        self,
        intent: StockOrderIntent,
        side: OrderSide,
        *,
        cano: str,
        acnt_prdt_cd: str,
    ) -> dict[str, Any]:
        ord_dvsn = "00"
        return {
            "CANO": cano,
            "ACNT_PRDT_CD": acnt_prdt_cd,
            "PDNO": intent.symbol,
            "ORD_DVSN": ord_dvsn,
            "ORD_QTY": str(intent.quantity),
            "ORD_UNPR": str(intent.limit_price),
            "SLL_BUY_DVSN_CD": "02" if side == OrderSide.BUY else "01",
        }


def build_order_service(client: KisHttpClient) -> OrderService:
    return OrderService(client=client)

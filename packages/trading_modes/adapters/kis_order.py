"""OrderPort adapter — OrderService + RiskGuard + EventStore audit (UC-002)."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from kis_core.client import KisHttpClient
from kis_core.config import KisProfile, ProfileKind
from kis_core.domestic.tr_registry import ORDER_CASH_PATH, cash_limit_tr_pair
from kis_core.errors import ProfileMismatchError
from kis_core.errors import ValidationError as KISValidationError
from kis_core.risk_guard import OrderRiskContext, RiskDenyError, RiskGuard
from kis_core.services.order import OrderSide, StockOrderIntent
from kis_core.services.orders import LiveConfirmFn, OrderService
from trading_modes.domain.dtos import OrderResultDTO, SubmitOrderCommand
from trading_modes.orchestrator import OrderSubmitFn


def make_kis_order_submit(
    *,
    run_blocking: Callable[[Awaitable[Any]], Any],
    build_profile: Callable[[], KisProfile],
    get_account: Callable[[], tuple[str, str]],
    risk_guard: RiskGuard,
    quote_age_sec: Callable[[str], float | None],
    audit: Callable[[str, dict], None],
    live_confirm: LiveConfirmFn | None = None,
) -> OrderSubmitFn:
    """Build a synchronous ``submit_order`` callback for ``ModeOrchestrator``."""

    def submit(cmd: SubmitOrderCommand) -> OrderResultDTO:
        prof = build_profile()
        cano, prdt = get_account()
        side = OrderSide.BUY if cmd.side == "BUY" else OrderSide.SELL
        intent = StockOrderIntent(symbol=cmd.symbol, quantity=cmd.qty, limit_price=cmd.price)
        tr_buy, tr_sell = cash_limit_tr_pair(prof.kind)
        client_order_id = cmd.client_order_id or cmd.correlation_id
        ctx = OrderRiskContext(
            profile_kind=prof.kind,
            client_order_id=client_order_id,
            quote_age_sec=quote_age_sec(cmd.symbol),
            live_trading_enabled=True,
        )

        async def doit() -> dict[str, Any]:
            async with KisHttpClient(prof) as cli:
                svc = OrderService(client=cli)
                return await svc.place_cash_limit(
                    intent,
                    side,
                    tr_buy=tr_buy,
                    tr_sell=tr_sell,
                    live_confirm=live_confirm if prof.kind == ProfileKind.LIVE else None,
                    cano=cano,
                    acnt_prdt_cd=prdt,
                    risk_guard=risk_guard,
                    risk_context=ctx,
                )

        try:
            reply = run_blocking(doit())
            audit(
                "order_response",
                {
                    "path": ORDER_CASH_PATH,
                    "body": reply,
                    "correlation_id": cmd.correlation_id,
                    "client_order_id": client_order_id,
                },
            )
            ok = isinstance(reply, dict) and reply.get("rt_cd") == "0"
            return OrderResultDTO(
                success=ok,
                client_order_id=client_order_id,
                message="" if ok else str(reply.get("msg1", "order failed")),
                raw=reply if isinstance(reply, dict) else {"raw": reply},
            )
        except RiskDenyError as exc:
            audit(
                "order_risk_deny",
                {
                    "rule_id": exc.rule_id,
                    "reason": exc.reason,
                    "correlation_id": cmd.correlation_id,
                },
            )
            return OrderResultDTO(success=False, message=str(exc))
        except (KISValidationError, ProfileMismatchError, ValueError) as exc:
            audit("order_failed", {"error": str(exc), "correlation_id": cmd.correlation_id})
            return OrderResultDTO(success=False, message=str(exc))

    return submit

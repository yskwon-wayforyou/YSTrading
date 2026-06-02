"""Mode orchestrator — routes actions to mode services (INT-001 §2.6)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Optional

from trading_modes.approval_gate import ApprovalGate
from trading_modes.daytrade.heuristic import DaytradeHeuristic
from trading_modes.domain.dtos import (
    ActionProposalDTO,
    ModeActionDTO,
    ModeActionResultDTO,
    OrderFormDTO,
    OrderResultDTO,
    SubmitOrderCommand,
    UiResultDTO,
    new_correlation_id,
)
from trading_modes.domain.mode import TradingMode
from trading_modes.longterm.scorer import LongtermScorer
from trading_modes.nl_command.parser import NlCommandService

OrderSubmitFn = Callable[[SubmitOrderCommand], OrderResultDTO]
InferenceFn = Callable[[dict[str, Any]], Optional[ActionProposalDTO]]


@dataclass
class ModeOrchestrator:
    approval_gate: ApprovalGate = field(default_factory=ApprovalGate)
    daytrade: DaytradeHeuristic = field(default_factory=DaytradeHeuristic)
    longterm: LongtermScorer = field(default_factory=LongtermScorer)
    nl_command: NlCommandService = field(default_factory=NlCommandService)
    submit_order: Optional[OrderSubmitFn] = None
    run_inference: Optional[InferenceFn] = None

    def on_mode_action(self, mode: TradingMode, action: ModeActionDTO) -> ModeActionResultDTO:
        if mode == TradingMode.MANUAL:
            return self._manual(action)
        if mode == TradingMode.DAY:
            return self._day(action)
        if mode == TradingMode.LONG:
            return self._long(action)
        if mode == TradingMode.AI:
            return self._ai(action)
        return ModeActionResultDTO(ok=False, message=f"unknown mode {mode}")

    def submit_manual_order(self, form: OrderFormDTO) -> UiResultDTO:
        errors: list[str] = []
        if not form.symbol.strip():
            errors.append("symbol required")
        if form.qty <= 0:
            errors.append("qty must be positive")
        if form.price <= 0:
            errors.append("price must be positive")
        if errors:
            return UiResultDTO(success=False, validation_errors=errors)

        cid = new_correlation_id()
        cmd = SubmitOrderCommand(
            symbol=form.symbol.strip(),
            side=form.side,
            qty=form.qty,
            price=form.price,
            profile=form.profile,
            correlation_id=cid,
            client_order_id=cid,
        )
        if self.submit_order is None:
            return UiResultDTO(
                success=False,
                validation_errors=["order port not configured"],
                correlation_short=cid[:8],
            )
        result = self.submit_order(cmd)
        return UiResultDTO(
            success=result.success,
            correlation_short=cid[:8],
            order=result,
        )

    def _manual(self, action: ModeActionDTO) -> ModeActionResultDTO:
        if action.action == "submit_order":
            form = OrderFormDTO(**action.payload)
            ui = self.submit_manual_order(form)
            return ModeActionResultDTO(ok=ui.success, message=";".join(ui.validation_errors), data={"ui": ui})
        return ModeActionResultDTO(ok=False, message="unsupported manual action")

    def _day(self, action: ModeActionDTO) -> ModeActionResultDTO:
        if action.action == "run_pattern":
            symbol = str(action.payload.get("symbol", ""))
            closes = action.payload.get("closes") or []
            suggestions = self.daytrade.suggest(symbol, list(closes))
            return ModeActionResultDTO(ok=True, data={"suggestions": [s.__dict__ for s in suggestions]})
        return ModeActionResultDTO(ok=False, message="unsupported day action")

    def _long(self, action: ModeActionDTO) -> ModeActionResultDTO:
        if action.action == "run_scoring":
            universe = action.payload.get("universe") or []
            ranks = self.longterm.score(list(universe))
            return ModeActionResultDTO(ok=True, data={"ranks": [r.__dict__ for r in ranks]})
        return ModeActionResultDTO(ok=False, message="unsupported long action")

    def _ai(self, action: ModeActionDTO) -> ModeActionResultDTO:
        if action.action == "request_inference":
            if self.run_inference is None:
                return ModeActionResultDTO(ok=False, message="inference not configured")
            proposal = self.run_inference(action.payload)
            if proposal is None:
                return ModeActionResultDTO(ok=False, message="no proposal")
            pending = self.approval_gate.submit_proposal(proposal)
            return ModeActionResultDTO(
                ok=True,
                data={"request_id": str(pending.request_id), "side": proposal.side},
            )
        if action.action == "approve":
            rid = action.payload.get("request_id")
            if not rid:
                return ModeActionResultDTO(ok=False, message="request_id required")
            from uuid import UUID

            self.approval_gate.approve(UUID(str(rid)), channel=str(action.payload.get("channel", "gui")))
            return ModeActionResultDTO(ok=True, message="approved")
        return ModeActionResultDTO(ok=False, message="unsupported ai action")

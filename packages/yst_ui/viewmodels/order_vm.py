"""Order ViewModel — delegates to trading_modes orchestrator (INT-001 §6)."""

from __future__ import annotations

from dataclasses import dataclass

from trading_modes.domain.dtos import ModeActionDTO, OrderFormDTO, UiResultDTO
from trading_modes.domain.mode import TradingMode
from trading_modes.orchestrator import ModeOrchestrator


@dataclass
class OrderViewModel:
    orchestrator: ModeOrchestrator

    def submit(self, form: OrderFormDTO) -> UiResultDTO:
        return self.orchestrator.submit_manual_order(form)

    def submit_via_action(self, form: OrderFormDTO) -> UiResultDTO:
        result = self.orchestrator.on_mode_action(
            TradingMode.MANUAL,
            ModeActionDTO(action="submit_order", payload=form.__dict__),
        )
        if not result.ok:
            return UiResultDTO(success=False, validation_errors=[result.message or "failed"])
        ui = result.data.get("ui")
        if isinstance(ui, UiResultDTO):
            return ui
        return UiResultDTO(success=result.ok, validation_errors=[result.message])

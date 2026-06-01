"""NBDE — ModeOrchestrator."""

from __future__ import annotations

import pytest

from trading_modes.domain.dtos import ModeActionDTO, OrderFormDTO, OrderResultDTO
from trading_modes.domain.mode import TradingMode
from trading_modes.orchestrator import ModeOrchestrator


@pytest.mark.unit
class TestOrchestratorNormal:
    def test_manual_submit(self) -> None:
        orch = ModeOrchestrator(
            submit_order=lambda cmd: OrderResultDTO(success=True, client_order_id=cmd.client_order_id),
        )
        ui = orch.submit_manual_order(
            OrderFormDTO(symbol="005930", side="BUY", qty=1, price=70000, profile="paper"),
        )
        assert ui.success


@pytest.mark.unit
class TestOrchestratorBoundary:
    def test_day_pattern_min_bars(self) -> None:
        orch = ModeOrchestrator()
        r = orch.on_mode_action(
            TradingMode.DAY,
            ModeActionDTO(action="run_pattern", payload={"symbol": "005930", "closes": [1, 2, 3]}),
        )
        assert r.ok
        assert r.data["suggestions"] == []


@pytest.mark.unit
class TestOrchestratorAbnormal:
    def test_validation_errors(self) -> None:
        orch = ModeOrchestrator()
        ui = orch.submit_manual_order(OrderFormDTO(symbol="", side="BUY", qty=0, price=0))
        assert not ui.success
        assert ui.validation_errors


@pytest.mark.unit
class TestOrchestratorExceptional:
    def test_ai_without_inference(self) -> None:
        orch = ModeOrchestrator()
        r = orch.on_mode_action(TradingMode.AI, ModeActionDTO(action="request_inference", payload={}))
        assert not r.ok

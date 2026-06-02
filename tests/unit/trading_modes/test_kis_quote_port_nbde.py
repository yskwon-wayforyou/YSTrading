"""NBDE — KisQuotePort + WS hub (P1-03, P2-05)."""

from __future__ import annotations

import time

import pytest

from kis_core.ws_optional import KisRealtimeHub
from trading_modes.adapters.kis_quote import KisQuotePort, QuoteUnavailableError


@pytest.mark.unit
class TestQuotePortNormal:
    def test_rest_snapshot_tier_a(self, monkeypatch) -> None:
        monkeypatch.delenv("AST_KIS_WS", raising=False)
        port = KisQuotePort(hub=KisRealtimeHub())
        snap = port.put_rest_snapshot("005930", 70000.0)
        assert snap.tier == "A"
        assert port.get_snapshot("005930").last_price == 70000.0


@pytest.mark.unit
class TestQuotePortBoundary:
    def test_stale_marks_tier_c(self, monkeypatch) -> None:
        monkeypatch.delenv("AST_KIS_WS", raising=False)
        port = KisQuotePort(hub=KisRealtimeHub(), stale_after_sec=0.01)
        port.put_rest_snapshot("005930", 1.0)
        time.sleep(0.02)
        assert port.is_stale("005930")
        assert port.current_tier("005930") == "C"


@pytest.mark.unit
class TestQuotePortAbnormal:
    def test_missing_symbol_raises(self) -> None:
        port = KisQuotePort(hub=KisRealtimeHub())
        with pytest.raises(QuoteUnavailableError):
            port.get_snapshot("005930")


@pytest.mark.unit
class TestQuotePortExceptional:
    def test_ws_fallback_footer_tier(self, monkeypatch) -> None:
        monkeypatch.setenv("AST_KIS_WS", "1")
        hub = KisRealtimeHub(silent_threshold_sec=0.02)
        port = KisQuotePort(hub=hub)
        port.put_rest_snapshot("005930", 100.0)
        hub.record_tick()
        time.sleep(0.03)
        hub.check_silent()
        assert hub.fallback_active
        assert port.current_tier("005930") == "C"

"""NBDE — KisRealtimeHub + fallback integration."""

from __future__ import annotations

import time

import pytest

from kis_core.ws_optional import KisRealtimeHub


@pytest.mark.unit
class TestWsHubNormal:
    def test_record_tick_clears_fallback(self, monkeypatch) -> None:
        monkeypatch.setenv("AST_KIS_WS", "1")
        hub = KisRealtimeHub(silent_threshold_sec=0.05)
        hub.record_tick()
        assert not hub.check_silent()


@pytest.mark.unit
class TestWsHubBoundary:
    def test_rest_poll_callback(self, monkeypatch) -> None:
        monkeypatch.setenv("AST_KIS_WS", "1")
        calls: list[str] = []

        hub = KisRealtimeHub(silent_threshold_sec=0.02, on_rest_poll=lambda: calls.append("poll"))
        hub.record_tick()
        time.sleep(0.03)
        hub.check_silent()
        assert calls == ["poll"]


@pytest.mark.unit
class TestWsHubExceptional:
    def test_ws_off_never_silent(self, monkeypatch) -> None:
        monkeypatch.delenv("AST_KIS_WS", raising=False)
        hub = KisRealtimeHub()
        assert hub.check_silent() is False

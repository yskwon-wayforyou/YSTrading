"""NBDE tests for WS→REST fallback coordinator."""

from __future__ import annotations

import time

import pytest

from kis_core.ws_fallback import WsRestFallback


@pytest.mark.unit
class TestWsFallbackNormal:
    def test_recent_tick_not_silent(self) -> None:
        fb = WsRestFallback(silent_threshold_sec=3.0)
        fb.record_tick()
        assert fb.check_silent() is False


@pytest.mark.unit
class TestWsFallbackBoundary:
    def test_triggers_poll_at_threshold(self) -> None:
        calls: list[str] = []
        fb = WsRestFallback(
            silent_threshold_sec=0.05,
            on_rest_poll=lambda: calls.append("poll"),
        )
        fb.record_tick()
        time.sleep(0.06)
        assert fb.check_silent() is True
        assert calls == ["poll"]


@pytest.mark.unit
class TestWsFallbackAbnormal:
    def test_poll_only_once_until_tick(self) -> None:
        n = 0

        def _poll() -> None:
            nonlocal n
            n += 1

        fb = WsRestFallback(silent_threshold_sec=0.02, on_rest_poll=_poll)
        fb.record_tick()
        time.sleep(0.03)
        fb.check_silent()
        fb.check_silent()
        assert n == 1


@pytest.mark.unit
class TestWsFallbackExceptional:
    def test_no_callback_still_marks_fallback(self) -> None:
        fb = WsRestFallback(silent_threshold_sec=0.01)
        fb.record_tick()
        time.sleep(0.02)
        assert fb.check_silent() is True
        assert fb.fallback_active is True

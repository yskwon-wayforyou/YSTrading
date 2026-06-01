"""Tier_B(WebSocket) bridge with REST fallback — P1-03, ARC-004."""

from __future__ import annotations

import os
from typing import Callable

from kis_core.ws_fallback import WsRestFallback


def websocket_env_enabled() -> bool:
    raw = os.environ.get("AST_KIS_WS", "").strip().lower()
    return raw in ("1", "true", "yes", "on")


def ws_status_hint(*, fallback_active: bool = False) -> str:
    if not websocket_env_enabled():
        return "WS: off — REST 또는 Tier_C"
    if fallback_active:
        return "WS: on — REST 폴백 사용 중"
    return "WS: on — 준실시간 WebSocket"


class KisRealtimeHub:
    """Coordinates optional WS ticks with silent-detection REST poll."""

    def __init__(
        self,
        *,
        silent_threshold_sec: float = 3.0,
        on_rest_poll: Callable[[], None] | None = None,
    ) -> None:
        self.requested_via_env = websocket_env_enabled()
        self._on_rest_poll = on_rest_poll
        self._fallback = WsRestFallback(
            silent_threshold_sec=silent_threshold_sec,
            on_rest_poll=self._handle_rest_poll,
        )

    def _handle_rest_poll(self) -> None:
        if self._on_rest_poll is not None:
            self._on_rest_poll()

    def record_tick(self) -> None:
        self._fallback.record_tick()

    def check_silent(self) -> bool:
        if not self.requested_via_env:
            return False
        return self._fallback.check_silent()

    @property
    def fallback_active(self) -> bool:
        return self._fallback.fallback_active

    def status_line(self) -> str:
        return ws_status_hint(fallback_active=self.fallback_active)

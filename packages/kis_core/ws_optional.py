"""Tier_B(WebSocket) 실시간 채널 — 환경 플래그·상태 문자열만 제공 (실제 소켓은 후속 단계에서 연결).

환경변수 ``AST_KIS_WS`` 가 참이어도 본 패키지는 아직 업스트림 브리지만 예약한다.
"""

from __future__ import annotations

import os


def websocket_env_enabled() -> bool:
    raw = os.environ.get("AST_KIS_WS", "").strip().lower()
    return raw in ("1", "true", "yes", "on")


def ws_status_hint() -> str:
    if websocket_env_enabled():
        return "WS 환경: on (브리지 연결은 선택 구현 단계)"
    return "WS: off — REST 또는 Tier_C"


class KisRealtimeHub:
    """UI 배지용 플레이스홀더; 이후 asyncio/WebSocket 세션을 붙인다."""

    def __init__(self) -> None:
        self.requested_via_env = websocket_env_enabled()

    def status_line(self) -> str:
        return ws_status_hint()

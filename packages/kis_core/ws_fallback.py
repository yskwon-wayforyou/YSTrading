"""WS silent detection → REST poll fallback — ARC-004, P1-03."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class WsRestFallback:
    silent_threshold_sec: float = 3.0
    on_rest_poll: Callable[[], None] | None = None
    _last_tick_at: float = field(default_factory=time.monotonic)
    _fallback_active: bool = field(default=False, init=False)

    def record_tick(self) -> None:
        self._last_tick_at = time.monotonic()
        self._fallback_active = False

    def check_silent(self) -> bool:
        silent = time.monotonic() - self._last_tick_at
        if silent >= self.silent_threshold_sec:
            if not self._fallback_active:
                self._fallback_active = True
                if self.on_rest_poll is not None:
                    self.on_rest_poll()
            return True
        return False

    @property
    def fallback_active(self) -> bool:
        return self._fallback_active

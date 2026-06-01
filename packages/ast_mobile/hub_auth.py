"""SyncHub session token auth — P5-01."""

from __future__ import annotations

import secrets
import time
from dataclasses import dataclass, field


@dataclass
class SessionTokenStore:
    ttl_sec: float = 3600.0
    _tokens: dict[str, float] = field(default_factory=dict)

    def issue(self) -> str:
        token = secrets.token_urlsafe(32)
        self._tokens[token] = time.monotonic() + self.ttl_sec
        return token

    def validate(self, token: str | None) -> bool:
        if not token:
            return False
        exp = self._tokens.get(token)
        if exp is None:
            return False
        if time.monotonic() > exp:
            self._tokens.pop(token, None)
            return False
        return True

    def revoke(self, token: str) -> None:
        self._tokens.pop(token, None)

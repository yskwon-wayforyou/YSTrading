from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import httpx

from kis_core.errors import TokenError


@dataclass
class _CachedToken:
    access_token: str
    expires_at: float


class AccessTokenManager:
    """OAuth2 client_credentials with in-memory cache."""

    def __init__(self, base_url: str, app_key: str, app_secret: str, http: httpx.AsyncClient):
        self._base = base_url.rstrip("/")
        self._app_key = app_key
        self._app_secret = app_secret
        self._http = http
        self._cache: _CachedToken | None = None

    def invalidate_cache(self) -> None:
        """Drop cached token (e.g. after HTTP 401 on API calls)."""

        self._cache = None

    async def get_access_token(self) -> str:
        now = time.time()
        if self._cache and now < self._cache.expires_at - 30:
            return self._cache.access_token
        token, expires_in = await self._issue()
        self._cache = _CachedToken(access_token=token, expires_at=now + float(expires_in))
        return token

    async def _issue(self) -> tuple[str, int]:
        url = f"{self._base}/oauth2/tokenP"
        body: dict[str, Any] = {
            "grant_type": "client_credentials",
            "appkey": self._app_key,
            "appsecret": self._app_secret,
        }
        resp = await self._http.post(url, json=body)
        if resp.status_code != 200:
            raise TokenError(f"token issue failed: HTTP {resp.status_code} {resp.text[:500]}")
        data = resp.json()
        try:
            return str(data["access_token"]), int(data.get("expires_in", 86400))
        except (KeyError, TypeError, ValueError) as e:
            raise TokenError(f"unexpected token payload: {data!r}") from e

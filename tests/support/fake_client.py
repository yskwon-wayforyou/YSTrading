from __future__ import annotations

from typing import Any

from kis_core.config import KisProfile


class FakeKisClient:
    """Minimal stand-in when httpx mocking is heavy."""

    def __init__(self, profile: KisProfile, *, token: str = "fake"):
        self._profile = profile
        self._token = token

    @property
    def profile(self) -> KisProfile:
        return self._profile

    async def post_json(
        self,
        path: str,
        *,
        tr_id: str,
        body: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        raise NotImplementedError

from __future__ import annotations

from typing import Any

import httpx

from kis_core.auth import AccessTokenManager
from kis_core.config import KisProfile
from kis_core.errors import KisApiError


class KisHttpClient:
    """Thin async REST wrapper with bearer injection."""

    def __init__(self, profile: KisProfile, *, client: httpx.AsyncClient | None = None):
        self._profile = profile
        self._own_client = client is None
        self._http = client or httpx.AsyncClient(timeout=30.0)
        base = str(profile.base_url).rstrip("/")
        self._tokens = AccessTokenManager(base, profile.app_key, profile.app_secret, self._http)

    @property
    def profile(self) -> KisProfile:
        return self._profile

    async def aclose(self) -> None:
        if self._own_client:
            await self._http.aclose()

    async def __aenter__(self) -> KisHttpClient:
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.aclose()

    async def post_json(
        self,
        path: str,
        *,
        tr_id: str,
        body: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        return await self._request("POST", path, tr_id=tr_id, json_body=body, headers=headers)

    async def get_json(
        self,
        path: str,
        *,
        tr_id: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        return await self._request("GET", path, tr_id=tr_id, params=params, headers=headers)

    async def _request(
        self,
        method: str,
        path: str,
        *,
        tr_id: str,
        json_body: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        url_path = path if path.startswith("/") else f"/{path}"
        url = f"{str(self._profile.base_url).rstrip('/')}{url_path}"
        resp: httpx.Response | None = None
        data: dict[str, Any] | None = None

        for attempt in range(2):
            token = await self._tokens.get_access_token()
            h = {
                "authorization": f"Bearer {token}",
                "appkey": self._profile.app_key,
                "appsecret": self._profile.app_secret,
                "tr_id": tr_id,
                "custtype": "P",
                "content-type": "application/json; charset=utf-8",
            }
            if headers:
                h.update(headers)

            resp = await self._http.request(method, url, headers=h, json=json_body, params=params)

            if resp.status_code == 401 and attempt == 0:
                self._tokens.invalidate_cache()
                continue

            try:
                parsed = resp.json()
            except Exception:
                raise KisApiError(
                    f"non-JSON body: {resp.text[:800]}",
                    status_code=resp.status_code,
                ) from None

            if not isinstance(parsed, dict):
                raise KisApiError("expected object JSON", status_code=resp.status_code)

            data = parsed
            break

        assert resp is not None and data is not None

        if resp.status_code == 401:
            raise KisApiError("Unauthorized (401)", status_code=401)

        rt_cd = str(data.get("rt_cd")) if "rt_cd" in data else None
        if rt_cd and rt_cd not in {"0"}:
            msg = str(data.get("msg1") or data.get("message") or data)
            raise KisApiError(msg, status_code=resp.status_code, rt_cd=rt_cd)

        if resp.status_code >= 400:
            raise KisApiError(f"HTTP {resp.status_code}: {data}", status_code=resp.status_code)

        return data

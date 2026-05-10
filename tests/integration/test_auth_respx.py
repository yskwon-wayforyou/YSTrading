import httpx
import pytest
import respx

from kis_core.auth import AccessTokenManager
from kis_core.client import KisHttpClient
from kis_core.config import KisProfile, ProfileKind


@pytest.mark.asyncio
@respx.mock
async def test_token_cached() -> None:
    route = respx.post("https://paper.mock.test/oauth2/tokenP").mock(
        return_value=httpx.Response(
            200,
            json={"access_token": "abc", "token_type": "Bearer", "expires_in": 3600},
        )
    )
    async with httpx.AsyncClient() as http:
        mgr = AccessTokenManager("https://paper.mock.test", "k", "s", http)
        assert await mgr.get_access_token() == "abc"
        assert await mgr.get_access_token() == "abc"
        assert route.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_kis_rt_cd_failure_raises() -> None:
    respx.post("https://paper.mock.test/oauth2/tokenP").mock(
        return_value=httpx.Response(200, json={"access_token": "t", "expires_in": 3600})
    )
    respx.get("https://paper.mock.test/uapi/ping").mock(
        return_value=httpx.Response(200, json={"rt_cd": "9", "msg1": "bad"})
    )
    profile = KisProfile(
        kind=ProfileKind.PAPER,
        base_url="https://paper.mock.test",
        app_key="k",
        app_secret="s",
    )
    async with KisHttpClient(profile) as cli:
        from kis_core.errors import KisApiError

        with pytest.raises(KisApiError) as ei:
            await cli.get_json("/uapi/ping", tr_id="TR")
        assert "bad" in str(ei.value)

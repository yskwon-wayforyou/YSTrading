import httpx
import pytest
import respx

from kis_core.client import KisHttpClient
from kis_core.config import KisProfile, ProfileKind


@pytest.mark.asyncio
@respx.mock
async def test_unauthorized_refresh_and_retry_success() -> None:
    tok = respx.post("https://paper.mock.test/oauth2/tokenP").mock(
        return_value=httpx.Response(200, json={"access_token": "fresh", "expires_in": 3600})
    )
    gx = respx.get("https://paper.mock.test/uapi/retry-sample").mock(
        side_effect=[
            httpx.Response(401, text="expired"),
            httpx.Response(200, json={"rt_cd": "0", "msg1": "ok"}),
        ]
    )

    profile = KisProfile(
        kind=ProfileKind.PAPER,
        base_url="https://paper.mock.test",
        app_key="k",
        app_secret="s",
    )
    async with KisHttpClient(profile) as cli:
        out = await cli.get_json("/uapi/retry-sample", tr_id="TR_RETRY")
        assert out["rt_cd"] == "0"
    assert gx.call_count == 2
    assert tok.call_count >= 2

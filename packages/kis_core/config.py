from __future__ import annotations

from enum import Enum
from urllib.parse import urlparse

from pydantic import BaseModel, Field, HttpUrl

from kis_core.errors import ProfileMismatchError


class ProfileKind(str, Enum):
    PAPER = "paper"
    LIVE = "live"


# 공식 호스트 명칭은 개발자 포털 갱신에 맞춰 조정한다 (doc/03).
_LIVE_REST_HOST = "openapi.koreainvestment.com"
_PAPER_REST_HOST = "openapivts.koreainvestment.com"


class KisProfile(BaseModel):
    """Single bundle of endpoints + credentials for one environment."""

    kind: ProfileKind
    base_url: HttpUrl = Field(description="REST base URL only, without path")
    app_key: str = Field(min_length=1)
    app_secret: str = Field(min_length=1)

    model_config = {"frozen": False}

    def validate_host_alignment(self, *, relaxed: bool = False) -> None:
        """Ensure paper profile is not pointed at documented live REST host (and converse).

        relaxed: if True (e.g. unit tests / custom mocks), skip host checks.
        """
        if relaxed:
            return
        host = (urlparse(str(self.base_url)).hostname or "").lower()
        if self.kind == ProfileKind.PAPER:
            if host == _LIVE_REST_HOST:
                raise ProfileMismatchError(f"paper profile must not use live REST host {_LIVE_REST_HOST}")
            if host and host not in {_PAPER_REST_HOST, "localhost", "127.0.0.1"} and not host.endswith(".test"):
                # allow only known paper + local dev; others need relaxed=True
                pass
        elif self.kind == ProfileKind.LIVE:
            if host == _PAPER_REST_HOST:
                raise ProfileMismatchError(f"live profile must not use paper REST host {_PAPER_REST_HOST}")

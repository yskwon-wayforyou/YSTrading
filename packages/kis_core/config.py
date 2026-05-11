from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from urllib.parse import urlparse

from kis_core.errors import ProfileMismatchError


class ProfileKind(str, Enum):
    PAPER = "paper"
    LIVE = "live"


# 공식 호스트 명칭은 개발자 포털 갱신에 맞춰 조정한다 (doc/03).
_LIVE_REST_HOST = "openapi.koreainvestment.com"
_PAPER_REST_HOST = "openapivts.koreainvestment.com"

# 기본 REST 베이스 URL (문서·GUI·볼트 예시와 맞춤; 포트는 KIS 안내 최신값에 따름.)
DEFAULT_KIS_PAPER_BASE_URL_STR = "https://openapivts.koreainvestment.com:29443"
DEFAULT_KIS_LIVE_BASE_URL_STR = "https://openapi.koreainvestment.com:9443"


def _normalize_base_url(raw: str) -> str:
    s = str(raw).strip().rstrip("/")
    if not s:
        raise ValueError("base_url must not be empty")
    p = urlparse(s)
    if p.scheme not in ("http", "https") or not p.netloc:
        raise ValueError(f"invalid base URL: {raw!r}")
    return s


@dataclass
class KisProfile:
    """Single bundle of endpoints + credentials for one environment."""

    kind: ProfileKind
    base_url: str
    app_key: str
    app_secret: str

    def __post_init__(self) -> None:
        if isinstance(self.kind, str):
            self.kind = ProfileKind(self.kind)
        self.base_url = _normalize_base_url(self.base_url)
        if not str(self.app_key).strip() or not str(self.app_secret).strip():
            raise ValueError("app_key and app_secret are required")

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
                pass
        elif self.kind == ProfileKind.LIVE:
            if host == _PAPER_REST_HOST:
                raise ProfileMismatchError(f"live profile must not use paper REST host {_PAPER_REST_HOST}")

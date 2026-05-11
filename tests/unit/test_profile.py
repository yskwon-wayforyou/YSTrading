import pytest

from kis_core.config import KisProfile, ProfileKind
from kis_core.errors import ProfileMismatchError


def test_paper_must_not_use_live_rest_host() -> None:
    p = KisProfile(
        kind=ProfileKind.PAPER,
        base_url="https://openapi.koreainvestment.com:9443",
        app_key="x",
        app_secret="y",
    )
    with pytest.raises(ProfileMismatchError):
        p.validate_host_alignment()


def test_live_must_not_use_vts_host() -> None:
    p = KisProfile(
        kind=ProfileKind.LIVE,
        base_url="https://openapivts.koreainvestment.com:29443",
        app_key="x",
        app_secret="y",
    )
    with pytest.raises(ProfileMismatchError):
        p.validate_host_alignment()


def test_mock_hosts_relaxed() -> None:
    paper = KisProfile(
        kind=ProfileKind.PAPER,
        base_url="https://paper.mock.test",
        app_key="x",
        app_secret="y",
    )
    paper.validate_host_alignment(relaxed=True)

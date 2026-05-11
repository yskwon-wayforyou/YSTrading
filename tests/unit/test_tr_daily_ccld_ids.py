"""일별 체결 TR 분기 검증."""

from kis_core.config import ProfileKind
from kis_core.domestic.tr_registry import INQUIRE_DAILY_CCLD_PATH, tr_inquire_daily_ccld


def test_tr_daily_ccld_paths() -> None:
    assert INQUIRE_DAILY_CCLD_PATH.endswith("/trading/inquire-daily-ccld")
    assert tr_inquire_daily_ccld(ProfileKind.PAPER) == "VTTC8001R"
    assert tr_inquire_daily_ccld(ProfileKind.LIVE) == "TTTC8001R"

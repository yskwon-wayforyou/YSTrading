from __future__ import annotations

from PySide6.QtCore import Qt

from gui_desktop.gui_settings import persist_account_fields
from kis_core.config import DEFAULT_KIS_LIVE_BASE_URL_STR, DEFAULT_KIS_PAPER_BASE_URL_STR


def recent_event_types(mw, *, last: int = 15) -> list[str]:
    """최근 이벤트 유형 목록(trading_quick_panel.reload_log 기준).

    reload_log 가 ``recent()`` DESC 순으로 채워 row 0 이 가장 최신이므로,
    여기서는 상단부터 ``last`` 개만 검사한다(과거 테스트는 하단만 보도록 해서 놓치는 버그 방지).
    """

    n = mw.log_table.rowCount()
    out: list[str] = []
    take = min(last, n)
    for r in range(take):
        it = mw.log_table.item(r, 2)
        if it is None:
            out.append("")
            continue
        raw = it.data(Qt.ItemDataRole.UserRole)
        out.append(str(raw) if raw else it.text())
    return out


def wait_for_log_event(mw, qtbot, event_type: str, *, timeout_ms: int = 5000) -> None:
    def ok() -> bool:
        return event_type in recent_event_types(mw, last=50)

    qtbot.waitUntil(ok, timeout=timeout_ms)


def fill_paper_profile_fields(mw) -> None:
    mw.set_profile_kind("paper")
    mw.paper_base_url.setText(DEFAULT_KIS_PAPER_BASE_URL_STR)
    mw.paper_app_key.setText("GUI_TEST_PAPER_KEY")
    mw.paper_app_secret.setText("GUI_TEST_PAPER_SECRET")
    mw.live_base_url.setText(DEFAULT_KIS_LIVE_BASE_URL_STR)
    mw.live_app_key.setText("_LIVE_DUMMY_")
    mw.live_app_secret.setText("_LIVE_DUMMY_SECRET_")


def fill_valid_cano_for_orders(mw) -> None:
    """주문·잔고 API에 필요한 8자리 계좌·상품코드를 채웁니다(테스트용)."""

    persist_account_fields(cano="12345678", acnt_prdt_cd="01")
    mw.cano.setText("12345678")
    mw.acnt_prdt.setText("01")
    refresh = getattr(mw, "refresh_account_combo", None)
    if callable(refresh):
        refresh()


def fill_live_profile_fields(mw) -> None:
    mw.set_profile_kind("live")
    mw.live_base_url.setText(DEFAULT_KIS_LIVE_BASE_URL_STR)
    mw.live_app_key.setText("GUI_TEST_LIVE_KEY")
    mw.live_app_secret.setText("GUI_TEST_LIVE_SECRET")
    mw.paper_base_url.setText(DEFAULT_KIS_PAPER_BASE_URL_STR)
    mw.paper_app_key.setText("_PAPER_DUMMY_")
    mw.paper_app_secret.setText("_PAPER_DUMMY_SECRET_")

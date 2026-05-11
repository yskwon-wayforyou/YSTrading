"""시세 탭: REST inquire-price + Qt 클릭."""

from __future__ import annotations

import re

import httpx
import respx
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox

from gui.test_helpers import fill_paper_profile_fields, recent_event_types, wait_for_log_event
from kis_core.config import DEFAULT_KIS_PAPER_BASE_URL_STR, ProfileKind
from kis_core.domestic import tr_registry as tr

BASE_P = DEFAULT_KIS_PAPER_BASE_URL_STR.rstrip("/")


def _tok_ok() -> httpx.Response:
    return httpx.Response(
        200,
        json={"access_token": "mock-access", "expires_in": 3600, "token_type": "Bearer"},
    )


@respx.mock
def test_quote_tab_paper_inquire_price_qt(main_window_tabs, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    qre = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/quotations/inquire-price")
    route = respx.get(qre).mock(
        return_value=httpx.Response(200, json={"rt_cd": "0", "output": {"stck_prpr": "70000"}}),
    )

    mw = main_window_tabs
    qp = mw.quote_panel
    assert qp is not None
    tabs = mw._tabs
    assert tabs is not None
    tabs.setCurrentWidget(mw.stock_analysis_panel)
    qtbot.waitUntil(lambda: qp.btn_quote_refresh.isVisible(), timeout=3000)

    fill_paper_profile_fields(mw)
    qp.sym_edit.setText("005930")

    qtbot.mouseClick(qp.btn_quote_refresh, Qt.MouseButton.LeftButton)

    qtbot.waitUntil(lambda: route.called, timeout=5000)
    mid = ProfileKind.PAPER
    assert route.calls[0].request.headers["tr_id"] == tr.tr_inquire_security_price(mid)
    wait_for_log_event(mw, qtbot, "quote_rest_ok")
    assert any(x.startswith("quote_rest") for x in recent_event_types(mw, last=80))

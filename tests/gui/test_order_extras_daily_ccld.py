"""추가 기능 탭: inquire-daily-ccld (doc/39)."""

from __future__ import annotations

import json
import re

import httpx
import respx
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox

from gui.test_helpers import fill_paper_profile_fields, fill_valid_cano_for_orders, wait_for_log_event
from gui_desktop.main import MainWindow
from kis_core.config import DEFAULT_KIS_PAPER_BASE_URL_STR
from kis_core.domestic import tr_registry as tr_reg

BASE_P = DEFAULT_KIS_PAPER_BASE_URL_STR.rstrip("/")


def _tok() -> httpx.Response:
    return httpx.Response(200, json={"access_token": "t", "expires_in": 3600})


_SAMPLE = {
    "rt_cd": "0",
    "output1": [
        {
            "pdno": "005930",
            "prdt_name": "삼성전자",
            "ord_dt": "20260110",
            "odno": "0000123",
            "sll_buy_dvsn_cd": "02",
            "ord_unpr": "71000",
            "ord_qty": "1",
            "tot_ccld_qty": "1",
            "avg_ccld_unpr": "71000",
        },
    ],
}


@respx.mock
def test_order_extras_inquire_daily_ccld_writes_table(main_window_tabs, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok())
    ccre = re.compile(rf"{re.escape(BASE_P)}{re.escape(tr_reg.INQUIRE_DAILY_CCLD_PATH)}(\?|$)")
    route = respx.get(ccre).mock(return_value=httpx.Response(200, json=_SAMPLE))

    mw: MainWindow = main_window_tabs
    ex = mw.order_extras
    assert ex is not None

    mw._tabs.setCurrentWidget(ex)
    fill_paper_profile_fields(mw)
    fill_valid_cano_for_orders(mw)

    qtbot.mouseClick(ex._btn_go, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: route.called, timeout=6000)

    hdr = route.calls[0].request.headers
    assert hdr.get("tr_id") == "VTTC8001R"
    assert ex._tbl.rowCount() >= 1
    assert ex._tbl.item(0, 0).text() == "005930"
    wait_for_log_event(mw, qtbot, "daily_ccld_ok")
    blob = json.loads(ex._raw_preview.toPlainText())
    assert blob.get("output1")


@respx.mock
def test_menu_account_focus_invokes_order_extras_inquiry(main_window_tabs, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok())
    ccre = re.compile(rf"{re.escape(BASE_P)}{re.escape(tr_reg.INQUIRE_DAILY_CCLD_PATH)}(\?|$)")
    route = respx.get(ccre).mock(return_value=httpx.Response(200, json=_SAMPLE))

    mw = main_window_tabs
    fill_paper_profile_fields(mw)
    fill_valid_cano_for_orders(mw)

    triggered = False
    for ma in mw.menuBar().actions():
        m = ma.menu()
        if m is None:
            continue
        if ma.text().replace("&", "").strip().startswith("계좌"):
            for a in m.actions():
                t = a.text().replace("&", "").strip()
                if "당일" in t and "체결" in t:
                    a.trigger()
                    triggered = True
                    break
        if triggered:
            break
    assert triggered
    qtbot.waitUntil(lambda: mw._tabs.currentWidget() is mw.order_extras, timeout=3000)
    qtbot.waitUntil(lambda: route.called, timeout=6000)
    assert mw.order_extras is not None and mw.order_extras._tbl.rowCount() >= 1

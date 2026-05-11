"""doc/30 TC-C2-GUI-02."""

import re

import httpx
import respx
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox

from gui.test_helpers import fill_paper_profile_fields
from kis_core.config import DEFAULT_KIS_PAPER_BASE_URL_STR

BASE_P = DEFAULT_KIS_PAPER_BASE_URL_STR.rstrip("/")


def _tok_ok() -> httpx.Response:
    return httpx.Response(
        200,
        json={"access_token": "mock-access", "expires_in": 3600, "token_type": "Bearer"},
    )


@respx.mock
def test_quote_apply_to_order_syncs_quick_fields(main_window_tabs, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    qre = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/quotations/inquire-price")
    route_price = respx.get(qre).mock(
        return_value=httpx.Response(
            200,
            json={"rt_cd": "0", "output": {"stck_prpr": "71200", "prdy_vrss": "100", "prdy_ctrt": "0.14"}},
        ),
    )

    mw = main_window_tabs
    qp = mw.quote_panel
    assert qp is not None
    assert mw.stock_analysis_panel is not None
    mw._tabs.setCurrentWidget(mw.stock_analysis_panel)
    fill_paper_profile_fields(mw)
    qp.sym_edit.setText("5930")
    qtbot.mouseClick(qp.btn_quote_refresh, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(
        lambda: route_price.called and ("71,200" in qp._headline.text() or "71200" in qp._headline.text()),
        timeout=5000,
    )

    mw.quick.px.setText("1")
    qtbot.mouseClick(qp.btn_apply_order, Qt.MouseButton.LeftButton)

    assert mw.quick.sym.text() == "005930"
    assert mw.quick.px.text() == "71200"

"""doc/30 TC-C2-GUI-01."""

import re

import httpx
import respx
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox

from gui.test_helpers import fill_paper_profile_fields, fill_valid_cano_for_orders
from kis_core.config import DEFAULT_KIS_PAPER_BASE_URL_STR

BASE_P = DEFAULT_KIS_PAPER_BASE_URL_STR.rstrip("/")


def _tok_ok() -> httpx.Response:
    return httpx.Response(
        200,
        json={"access_token": "mock-access", "expires_in": 3600, "token_type": "Bearer"},
    )


@respx.mock
def test_dashboard_table_after_balance(main_window_tabs, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    bal_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/inquire-balance")
    respx.get(bal_re).mock(
        return_value=httpx.Response(
            200,
            json={
                "rt_cd": "0",
                "output2": {"tot_evlu_amt": "123", "dnca_tot_amt": "45"},
                "output1": [
                    {
                        "pdno": "005930",
                        "prdt_name": "삼성전자",
                        "hldg_qty": "2",
                        "pchs_avg_pric": "60000",
                        "prpr": "70000",
                        "evlu_amt": "140000",
                    },
                ],
            },
        ),
    )

    mw = main_window_tabs
    db = mw.dashboard_panel
    assert db is not None
    mw._tabs.setCurrentWidget(db)
    fill_paper_profile_fields(mw)
    fill_valid_cano_for_orders(mw)

    qtbot.mouseClick(db.btn_balance, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: db._table.rowCount() >= 2, timeout=5000)
    # row 0: account header; holdings start from row 1
    assert db._table.item(1, 0) is not None
    assert db._table.item(1, 0).text() == "005930"

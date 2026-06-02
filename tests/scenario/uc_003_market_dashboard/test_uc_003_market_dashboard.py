"""UC-003 — Market dashboard (SCR-HOME): indices strip + integrated balance snapshot."""

from __future__ import annotations

import re
from typing import Any

import httpx
import pytest
import respx
from PySide6.QtCore import Qt

from gui.test_helpers import fill_paper_profile_fields, fill_valid_cano_for_orders
from kis_core.config import DEFAULT_KIS_PAPER_BASE_URL_STR

BASE_P = DEFAULT_KIS_PAPER_BASE_URL_STR.rstrip("/")

pytestmark = [pytest.mark.scenario]


def _tok_ok() -> httpx.Response:
    return httpx.Response(
        200,
        json={"access_token": "mock-access", "expires_in": 3600, "token_type": "Bearer"},
    )


def _balance_sample_json() -> dict[str, Any]:
    return {
        "rt_cd": "0",
        "output2": {"tot_evlu_amt": "123456", "dnca_tot_amt": "45000", "evlu_pfls_smtl_amt": "-1200"},
        "output1": [
            {
                "pdno": "005930",
                "prdt_name": "삼성전자",
                "hldg_qty": "2",
                "pchs_avg_pric": "60000",
                "prpr": "68000",
                "evlu_amt": "136000",
            },
        ],
    }


@respx.mock
@pytest.mark.normal
def test_uc_003_normal_dashboard_balance_and_strip(
    main_window_tabs,
    qtbot,
    scenario_session,
    noop_message_boxes,
    unblock_run_blocking,
) -> None:
    scenario_session.begin(uc="UC-003", scr="SCR-HOME", nbde="N", test_nodeid="uc003_normal")
    win = main_window_tabs
    db = win.dashboard_panel
    assert db is not None

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    bal_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/inquire-balance")
    respx.get(bal_re).mock(return_value=httpx.Response(200, json=_balance_sample_json()))

    def step_focus() -> None:
        win._focus_tab(db)
        assert win._tabs is not None and win._tabs.currentWidget() is db

    scenario_session.step(
        title="1. 현황 탭으로 이동",
        expectation="현황",
        capture_widget=win,
        action=step_focus,
    )

    fill_paper_profile_fields(win)
    fill_valid_cano_for_orders(win)

    def step_profile() -> None:
        assert win.current_profile_kind() == "paper"

    scenario_session.step(
        title="2. 모의투자 + 계좌 입력",
        expectation="모의투자",
        capture_widget=win,
        action=step_profile,
    )

    qtbot.mouseClick(db.btn_balance, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: db._table.rowCount() >= 2, timeout=5000)

    def step_balance() -> None:
        # row 0: account header; holdings start from row 1
        assert db._table.item(1, 0) is not None
        assert db._table.item(1, 0).text() == "005930"
        assert db._kpi_val_tot.text() != "—"

    scenario_session.step(
        title="3. 통합잔고 조회 반영",
        expectation="보유목록 1개 이상 + KPI 갱신",
        capture_widget=win,
        action=step_balance,
    )

    def step_strip() -> None:
        assert "지수·환율" in db._market_strip.text()

    scenario_session.step(
        title="4. 지수·환율 스트립 표시",
        expectation="지수·환율",
        capture_widget=win,
        action=step_strip,
    )


"""UC-002 — manual paper order via trading_modes orchestrator."""

from __future__ import annotations

import re

import httpx
import pytest
import respx
from PySide6.QtCore import Qt

from gui.test_helpers import (
    fill_paper_profile_fields,
    fill_valid_cano_for_orders,
    recent_event_types,
)
from kis_core.config import DEFAULT_KIS_PAPER_BASE_URL_STR

BASE_P = DEFAULT_KIS_PAPER_BASE_URL_STR.rstrip("/")

pytestmark = [pytest.mark.scenario]


def _tok_ok() -> httpx.Response:
    return httpx.Response(
        200,
        json={"access_token": "mock-access", "expires_in": 3600, "token_type": "Bearer"},
    )


def _ok_rt() -> httpx.Response:
    return httpx.Response(200, json={"rt_cd": "0", "msg1": "ok"})


@respx.mock
@pytest.mark.normal
def test_uc_002_normal_paper_buy(
    main_window,
    qtbot,
    monkeypatch,
    scenario_session,
    noop_message_boxes,
    unblock_run_blocking,
) -> None:
    scenario_session.begin(uc="UC-002", scr="SCR-ORDER", nbde="N", test_nodeid="uc002_normal")

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=_ok_rt())

    fill_paper_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)

    def step_profile() -> None:
        assert main_window.current_profile_kind() == "paper"

    scenario_session.step(
        title="1. 모의투자 프로필 확인",
        expectation="모의투자",
        capture_widget=main_window,
        action=step_profile,
    )

    main_window.sym.setText("005930")
    main_window.qty.setText("1")
    main_window.px.setText("70000")

    def step_form() -> None:
        assert main_window.sym.text() == "005930"

    scenario_session.step(
        title="2. 주문서 입력",
        expectation="매수·종목",
        capture_widget=main_window,
        action=step_form,
    )

    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(800)

    def step_order() -> None:
        assert order.call_count >= 1
        assert "order_response" in recent_event_types(main_window)

    scenario_session.step(
        title="3. 주문 확인",
        expectation="order_response 감사",
        capture_widget=main_window,
        action=step_order,
    )


@respx.mock
@pytest.mark.boundary
def test_uc_002_boundary_min_qty(
    main_window,
    qtbot,
    monkeypatch,
    noop_message_boxes,
    unblock_run_blocking,
) -> None:
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=_ok_rt())
    fill_paper_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)
    main_window.sym.setText("005930")
    main_window.qty.setText("1")
    main_window.px.setText("1")
    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(800)
    assert order.call_count >= 1


def test_uc_002_abnormal_invalid_cano(
    main_window,
    qtbot,
    monkeypatch,
    noop_message_boxes,
) -> None:
    warns: list[str] = []
    monkeypatch.setattr(
        "PySide6.QtWidgets.QMessageBox.warning",
        lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""),
    )
    fill_paper_profile_fields(main_window)
    main_window.cano.setText("123")
    main_window.sym.setText("005930")
    main_window.qty.setText("1")
    main_window.px.setText("70000")
    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(300)
    assert any("계좌" in w for w in warns)


@respx.mock
@pytest.mark.exceptional
def test_uc_002_exceptional_order_503(
    main_window,
    qtbot,
    monkeypatch,
    noop_message_boxes,
    unblock_run_blocking,
) -> None:
    crit: list[str] = []
    monkeypatch.setattr(
        "PySide6.QtWidgets.QMessageBox.critical",
        lambda *a, **k: crit.append(str(a[2]) if len(a) > 2 else ""),
    )
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    respx.post(ord_re).mock(return_value=httpx.Response(503, text="boom"))
    fill_paper_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)
    main_window.sym.setText("005930")
    main_window.qty.setText("1")
    main_window.px.setText("70000")
    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(800)
    assert crit or "order_failed" in recent_event_types(main_window)

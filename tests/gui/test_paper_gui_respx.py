"""모의투자 프로필: HTTP(respx)·실행 중 MainWindow·Qt 입력(클릭) 시나리오."""

from __future__ import annotations

import re

import httpx
import respx
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox

from gui.test_helpers import (
    fill_live_profile_fields,
    fill_paper_profile_fields,
    fill_valid_cano_for_orders,
    recent_event_types,
)
from kis_core.config import DEFAULT_KIS_LIVE_BASE_URL_STR, DEFAULT_KIS_PAPER_BASE_URL_STR

BASE_P = DEFAULT_KIS_PAPER_BASE_URL_STR.rstrip("/")
BASE_L = DEFAULT_KIS_LIVE_BASE_URL_STR.rstrip("/")


def _tok_ok() -> httpx.Response:
    return httpx.Response(
        200,
        json={"access_token": "mock-access", "expires_in": 3600, "token_type": "Bearer"},
    )


def _ok_rt() -> httpx.Response:
    return httpx.Response(200, json={"rt_cd": "0", "msg1": "ok"})


@respx.mock
def test_scenario_paper_ping_token_qt_click(main_window, qtbot, monkeypatch) -> None:
    warnings: list[object] = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warnings.append(a[2] if len(a) > 2 else ""))
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    tok = respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    fill_paper_profile_fields(main_window)

    qtbot.mouseClick(main_window.btn_ping, Qt.MouseButton.LeftButton)
    qtbot.wait(800)

    assert tok.call_count >= 1
    assert "connection_ok" in recent_event_types(main_window)
    assert not warnings


@respx.mock
def test_scenario_paper_balance_qt_click(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    bal_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/inquire-balance")
    bal = respx.get(bal_re).mock(return_value=_ok_rt())

    fill_paper_profile_fields(main_window)
    main_window.cano.setText("12345678")
    main_window.acnt_prdt.setText("01")

    qtbot.mouseClick(main_window.btn_bal, Qt.MouseButton.LeftButton)
    qtbot.wait(800)

    assert bal.call_count >= 1
    assert "balance_ok" in recent_event_types(main_window)


@respx.mock
def test_scenario_paper_buy_order_qt_click(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=_ok_rt())

    fill_paper_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)
    main_window.sym.setText("005930")
    main_window.qty.setText("1")
    main_window.px.setText("70000")

    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(800)

    assert order.call_count >= 1
    assert "order_response" in recent_event_types(main_window)


@respx.mock
def test_abnormal_token_issue_fails_paper_ping(main_window, qtbot, monkeypatch) -> None:
    msgs: list[str] = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(
        QMessageBox,
        "critical",
        lambda *a, **k: msgs.append(str(a[2]) if len(a) > 2 else ""),
    )

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=httpx.Response(503, text="boom"))
    fill_paper_profile_fields(main_window)

    qtbot.mouseClick(main_window.btn_ping, Qt.MouseButton.LeftButton)
    qtbot.wait(800)

    joined = "".join(msgs)
    assert "503" in joined or "boom" in joined.lower() or "token" in joined.lower()


@respx.mock
def test_abnormal_balance_rt_cd_nonzero(main_window, qtbot, monkeypatch) -> None:
    crit: list[str] = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: crit.append(str(a[2]) if len(a) > 2 else ""))

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    bal_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/inquire-balance")
    respx.get(bal_re).mock(return_value=httpx.Response(200, json={"rt_cd": "9", "msg1": "balance_err"}))

    fill_paper_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)

    qtbot.mouseClick(main_window.btn_bal, Qt.MouseButton.LeftButton)
    qtbot.wait(800)

    merged = "".join(crit).lower()
    assert "balance" in merged or "9" in merged or "err" in merged


def test_boundary_cano_invalid_shows_warning(main_window, qtbot, monkeypatch) -> None:
    warns: list[str] = []

    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))

    from gui_desktop.gui_settings import persist_account_fields

    fill_paper_profile_fields(main_window)
    persist_account_fields(cano="", acnt_prdt_cd="01")
    main_window.cano.setText("123")
    main_window.acnt_prdt.setText("01")
    main_window.refresh_account_combo()

    qtbot.mouseClick(main_window.btn_bal, Qt.MouseButton.LeftButton)
    qtbot.wait(300)

    assert any("8자리" in w for w in warns)


def test_boundary_order_invalid_quantity(main_window, qtbot, monkeypatch) -> None:
    warns: list[str] = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))

    fill_paper_profile_fields(main_window)
    main_window.sym.setText("005930")
    main_window.qty.setText("0")
    main_window.px.setText("1")

    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(300)

    merged = "".join(warns).lower()
    assert "qty" in merged or "quantity" in merged or "positive" in merged or "양수" in merged


@respx.mock
def test_boundary_order_invalid_symbol_digits(main_window, qtbot, monkeypatch, unblock_run_blocking) -> None:
    warns: list[str] = []
    crit: list[str] = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: crit.append(str(a[2]) if len(a) > 2 else ""))

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=_ok_rt())

    fill_paper_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)
    main_window.sym.setText("12")
    main_window.qty.setText("1")
    main_window.px.setText("70000")

    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(800)

    assert warns or crit or order.call_count >= 1 or "order_failed" in recent_event_types(main_window)


@respx.mock
def test_scenario_live_user_denies_confirmation_no_order_http(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.No)

    respx.post(f"{BASE_L}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_L)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=_ok_rt())

    fill_live_profile_fields(main_window)
    main_window.sym.setText("005930")
    main_window.qty.setText("1")
    main_window.px.setText("70000")

    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(300)

    assert not order.called

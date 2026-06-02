"""투자자 실사용 시나리오 — UI 입력·클릭 + respx 모의증권 (doc/35~37).

실계좌·실체결(IVS-LIVE-*)는 수동 체크리스트로만 검증한다.
"""

from __future__ import annotations

import json
import re
from typing import Any

import httpx
import pytest
import respx
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialogButtonBox, QMessageBox

from gui.test_helpers import (
    fill_live_profile_fields,
    fill_paper_profile_fields,
    fill_valid_cano_for_orders,
    recent_event_types,
    wait_for_log_event,
)
from gui_desktop.gui_settings import load_gui_settings
from gui_desktop.hts_environment_dialog import HtsEnvironmentDialog
from gui_desktop.settings_dialog import SettingsDialog
from kis_core.config import DEFAULT_KIS_LIVE_BASE_URL_STR, DEFAULT_KIS_PAPER_BASE_URL_STR, ProfileKind

BASE_P = DEFAULT_KIS_PAPER_BASE_URL_STR.rstrip("/")
BASE_L = DEFAULT_KIS_LIVE_BASE_URL_STR.rstrip("/")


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


def _noop_boxes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *a, **k: QMessageBox.StandardButton.Yes,
    )


def _trigger_screen_menu(main_window_tabs, plain: str) -> None:
    mw = main_window_tabs
    for a in mw._hts_screen_actions:
        if a.text().replace("&", "") == plain:
            a.trigger()
            return
    pytest.fail(f"no screen menu action: {plain!r}")


@respx.mock
def test_ivs_shell_has_seven_tabs(main_window_tabs, qtbot) -> None:
    mw = main_window_tabs
    assert mw._tabs is not None
    assert mw._tabs.count() == 8


@respx.mock
def test_ivs_dashboard_balance_fills_holdings(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    bal_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/inquire-balance")
    respx.get(bal_re).mock(return_value=httpx.Response(200, json=_balance_sample_json()))

    mw = main_window_tabs
    db = mw.dashboard_panel
    assert db is not None
    mw._tabs.setCurrentWidget(db)
    fill_paper_profile_fields(mw)
    fill_valid_cano_for_orders(mw)

    qtbot.mouseClick(db.btn_balance, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: db._table.rowCount() >= 2, timeout=5000)
    # row 0: account header; holdings start from row 1
    assert db._table.item(1, 0).text() == "005930"


@respx.mock
def test_ivs_dashboard_kpi_after_balance(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    bal_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/inquire-balance")
    respx.get(bal_re).mock(return_value=httpx.Response(200, json=_balance_sample_json()))

    mw = main_window_tabs
    db = mw.dashboard_panel
    mw._tabs.setCurrentWidget(db)
    fill_paper_profile_fields(mw)
    fill_valid_cano_for_orders(mw)
    qtbot.mouseClick(db.btn_balance, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: db._kpi_val_tot.text() != "—", timeout=5000)
    assert db._kpi_val_tot.text() != "—"


@respx.mock
def test_ivs_trading_panel_balance_audit(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    bal_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/inquire-balance")
    respx.get(bal_re).mock(return_value=httpx.Response(200, json=_balance_sample_json()))

    mw = main_window_tabs
    fill_paper_profile_fields(mw)
    fill_valid_cano_for_orders(mw)
    qtbot.mouseClick(mw.btn_bal, Qt.MouseButton.LeftButton)
    wait_for_log_event(mw, qtbot, "balance_ok")


@respx.mock
def test_ivs_paper_connection_ok(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    mw = main_window_tabs
    fill_paper_profile_fields(mw)
    qtbot.mouseClick(mw.btn_ping, Qt.MouseButton.LeftButton)
    wait_for_log_event(mw, qtbot, "connection_ok")


@respx.mock
def test_ivs_quote_refresh_logs_ok(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    qre = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/quotations/inquire-price")
    respx.get(qre).mock(
        return_value=httpx.Response(200, json={"rt_cd": "0", "output": {"stck_prpr": "70000"}}),
    )

    mw = main_window_tabs
    qp = mw.quote_panel
    mw._tabs.setCurrentWidget(mw.stock_analysis_panel)
    fill_paper_profile_fields(mw)
    qp.sym_edit.setText("005930")
    qtbot.mouseClick(qp.btn_quote_refresh, Qt.MouseButton.LeftButton)
    wait_for_log_event(mw, qtbot, "quote_rest_ok")


@respx.mock
def test_ivs_quote_apply_updates_trading_fields(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    qre = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/quotations/inquire-price")
    respx.get(qre).mock(
        return_value=httpx.Response(200, json={"rt_cd": "0", "output": {"stck_prpr": "71200"}}),
    )

    mw = main_window_tabs
    qp = mw.quote_panel
    mw._tabs.setCurrentWidget(mw.stock_analysis_panel)
    fill_paper_profile_fields(mw)
    qp.sym_edit.setText("005930")
    qtbot.mouseClick(qp.btn_quote_refresh, Qt.MouseButton.LeftButton)
    qtbot.wait(300)
    qtbot.mouseClick(qp.btn_apply_order, Qt.MouseButton.LeftButton)
    qtbot.wait(200)
    assert mw.sym.text() == "005930"
    assert mw.px.text() == "71200"


@respx.mock
def test_ivs_paper_buy_sends_cano_in_json(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    bodies: list[dict[str, Any]] = []

    def _capture(request: httpx.Request) -> httpx.Response:
        bodies.append(json.loads(request.content.decode("utf-8")))
        return httpx.Response(200, json={"rt_cd": "0", "msg1": "ok"})

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    respx.post(ord_re).mock(side_effect=_capture)

    mw = main_window_tabs
    fill_paper_profile_fields(mw)
    fill_valid_cano_for_orders(mw)
    mw.sym.setText("005930")
    mw.qty.setText("1")
    mw.px.setText("70000")
    qtbot.mouseClick(mw.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: bool(bodies), timeout=5000)
    assert bodies[-1].get("CANO") == "12345678"
    assert bodies[-1].get("ACNT_PRDT_CD") == "01"
    assert bodies[-1].get("PDNO") == "005930"


@respx.mock
def test_ivs_paper_sell_order_logged(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    respx.post(ord_re).mock(return_value=httpx.Response(200, json={"rt_cd": "0"}))

    mw = main_window_tabs
    fill_paper_profile_fields(mw)
    fill_valid_cano_for_orders(mw)
    mw.sym.setText("005930")
    mw.qty.setText("1")
    mw.px.setText("71000")
    qtbot.mouseClick(mw.btn_sell, Qt.MouseButton.LeftButton)
    wait_for_log_event(mw, qtbot, "order_response")


@respx.mock
def test_ivs_trading_buy_then_sell_two_events(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    respx.post(ord_re).mock(return_value=httpx.Response(200, json={"rt_cd": "0"}))

    mw = main_window_tabs
    fill_paper_profile_fields(mw)
    fill_valid_cano_for_orders(mw)
    mw.sym.setText("005930")
    mw.qty.setText("1")
    mw.px.setText("70000")
    qtbot.mouseClick(mw.btn_buy, Qt.MouseButton.LeftButton)
    wait_for_log_event(mw, qtbot, "order_response")
    qtbot.mouseClick(mw.btn_sell, Qt.MouseButton.LeftButton)
    wait_for_log_event(mw, qtbot, "order_response")
    assert recent_event_types(mw, last=20).count("order_response") >= 2


def test_ivs_order_blocked_when_cano_invalid(main_window_tabs, qtbot, monkeypatch) -> None:
    warns: list[str] = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))

    mw = main_window_tabs
    fill_paper_profile_fields(mw)
    mw.cano.setText("1234567")
    mw.acnt_prdt.setText("01")
    mw.sym.setText("005930")
    mw.qty.setText("1")
    mw.px.setText("70000")
    qtbot.mouseClick(mw.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(200)
    assert warns
    assert any("8자리" in w for w in warns)


@respx.mock
def test_ivs_watchlist_add_button(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    mw = main_window_tabs
    qp = mw.quote_panel
    mw._tabs.setCurrentWidget(mw.stock_analysis_panel)
    before = qp._lst_watch.count()
    qp.sym_edit.setText("005930")
    qtbot.mouseClick(qp._btn_watch_add, Qt.MouseButton.LeftButton)
    qtbot.wait(200)
    assert qp._lst_watch.count() == before + 1


@respx.mock
def test_ivs_recent_list_after_quote(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    qre = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/quotations/inquire-price")
    respx.get(qre).mock(
        return_value=httpx.Response(200, json={"rt_cd": "0", "output": {"stck_prpr": "70000"}}),
    )

    mw = main_window_tabs
    qp = mw.quote_panel
    mw._tabs.setCurrentWidget(mw.stock_analysis_panel)
    fill_paper_profile_fields(mw)
    qp.sym_edit.setText("000660")
    qtbot.mouseClick(qp.btn_quote_refresh, Qt.MouseButton.LeftButton)
    qtbot.wait(300)
    assert qp._lst_recent.count() >= 1


@respx.mock
def test_ivs_double_quote_two_audit_events(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    qre = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/quotations/inquire-price")
    respx.get(qre).mock(
        return_value=httpx.Response(200, json={"rt_cd": "0", "output": {"stck_prpr": "70000"}}),
    )

    mw = main_window_tabs
    qp = mw.quote_panel
    mw._tabs.setCurrentWidget(mw.stock_analysis_panel)
    fill_paper_profile_fields(mw)
    qp.sym_edit.setText("005930")
    qtbot.mouseClick(qp.btn_quote_refresh, Qt.MouseButton.LeftButton)
    qtbot.wait(200)
    qtbot.mouseClick(qp.btn_quote_refresh, Qt.MouseButton.LeftButton)
    qtbot.wait(200)
    assert recent_event_types(mw, last=30).count("quote_rest_ok") >= 2


def test_ivs_fill_qty_from_notional_krw(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    mw = main_window_tabs
    mw.px.setText("50000")
    mw.order_amt_krw.setText("200000")
    qtbot.mouseClick(mw.btn_fill_qty_from_krw, Qt.MouseButton.LeftButton)
    qtbot.wait(100)
    assert mw.qty.text() == "4"


@respx.mock
def test_ivs_history_refresh_order_filter_shows_order_events(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    respx.post(ord_re).mock(return_value=httpx.Response(200, json={"rt_cd": "0"}))

    mw = main_window_tabs
    hp = mw.history_panel
    fill_paper_profile_fields(mw)
    fill_valid_cano_for_orders(mw)
    mw.sym.setText("005930")
    mw.qty.setText("1")
    mw.px.setText("70000")
    qtbot.mouseClick(mw.btn_buy, Qt.MouseButton.LeftButton)
    wait_for_log_event(mw, qtbot, "order_response")

    hp.cb.setCurrentIndex(1)
    qtbot.mouseClick(hp.btn, Qt.MouseButton.LeftButton)
    qtbot.wait(200)
    assert hp.table.rowCount() >= 1
    assert hp.table.item(0, 2) is not None
    assert hp.table.item(0, 2).data(Qt.ItemDataRole.UserRole).startswith("order")


def test_ivs_profile_menu_paper_sync(main_window_tabs, qtbot) -> None:
    mw = main_window_tabs
    mw.quick.set_profile_kind(ProfileKind.PAPER.value)
    qtbot.wait(80)
    assert "모의" in mw.quick._banner.text() or "모의투자" in mw.quick._banner.text()


def test_ivs_nav_stock_analysis_and_trading(main_window_tabs, qtbot) -> None:
    mw = main_window_tabs
    mw._tabs.setCurrentWidget(mw.stock_analysis_panel)
    assert mw._tabs.currentWidget() is mw.stock_analysis_panel
    mw._tabs.setCurrentWidget(mw.quick)
    assert mw._tabs.currentWidget() is mw.quick


def test_ivs_nav_all_major_tabs(main_window_tabs, qtbot) -> None:
    mw = main_window_tabs
    for w in (
        mw.dashboard_panel,
        mw.stock_analysis_panel,
        mw.ml_model_panel,
        mw.quick,
        mw.news_panel,
        mw.history_panel,
        mw.order_extras,
    ):
        mw._tabs.setCurrentWidget(w)
        assert mw._tabs.currentWidget() is w


def test_ivs_market_strip_updates_with_stub(main_window_tabs, qtbot, monkeypatch) -> None:
    mw = main_window_tabs
    db = mw.dashboard_panel

    monkeypatch.setattr(
        "gui_desktop.hts_dashboard_panel.fetch_naver_kospi_kosdaq_indices",
        lambda **_: {"KOSPI": 3000.0, "KOSDAQ": 880.0},
    )
    monkeypatch.setattr(
        "gui_desktop.hts_dashboard_panel.fetch_frankfurter_usd_krw",
        lambda **_: 1400.0,
    )

    db._refresh_market_strip()
    qtbot.wait(50)
    t = db._market_strip.text()
    assert "KOSPI" in t or "3000" in t


@respx.mock
def test_ivs_file_menu_ping_triggers_connection(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    mw = main_window_tabs
    fill_paper_profile_fields(mw)
    for ag in mw.menuBar().actions():
        m = ag.menu()
        if m is None or "파일" not in ag.text():
            continue
        for a in m.actions():
            if "연결" in a.text().replace("&", ""):
                a.trigger()
                break
        else:
            continue
        break
    else:
        pytest.fail("file menu ping not found")
    wait_for_log_event(mw, qtbot, "connection_ok")


def test_ivs_help_ops_hint_does_not_crash(main_window_tabs, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    mw = main_window_tabs
    for ag in mw.menuBar().actions():
        m = ag.menu()
        if m is None or "도움말" not in ag.text():
            continue
        for a in m.actions():
            if "운영" in a.text().replace("&", ""):
                a.trigger()
                return
    pytest.fail("ops hint action missing")


def test_ivs_help_screen_guide_does_not_crash(main_window_tabs, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    mw = main_window_tabs
    for ag in mw.menuBar().actions():
        m = ag.menu()
        if m is None or "도움말" not in ag.text():
            continue
        for a in m.actions():
            if "시세" in a.text().replace("&", "") and "차트" in a.text().replace("&", ""):
                a.trigger()
                return
    pytest.fail("screen guide action missing")


def test_ivs_hts_environment_dialog_accept(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    dlg = HtsEnvironmentDialog(main_window_tabs, on_saved=lambda: None)
    qtbot.addWidget(dlg)
    box = dlg.findChild(QDialogButtonBox)
    assert box is not None
    ok_btn = box.button(QDialogButtonBox.StandardButton.Ok)
    qtbot.mouseClick(ok_btn, Qt.MouseButton.LeftButton)
    qtbot.wait(100)


def test_ivs_chart_panel_combo_present(main_window_tabs, qtbot) -> None:
    mw = main_window_tabs
    mw._tabs.setCurrentWidget(mw.stock_analysis_panel)
    assert mw.chart_panel.cb_chart_target.count() >= 3


def test_ivs_news_panel_has_open_button(main_window_tabs, qtbot) -> None:
    mw = main_window_tabs
    np = mw.news_panel
    mw._tabs.setCurrentWidget(np)
    assert np._btn_open.isVisible()


def test_ivs_order_extras_placeholder_visible(main_window_tabs, qtbot) -> None:
    mw = main_window_tabs
    ex = mw.order_extras
    mw._tabs.setCurrentWidget(ex)
    assert ex.isVisible()


def test_ivs_order_notional_label_updates(main_window_tabs, qtbot) -> None:
    mw = main_window_tabs
    mw.qty.setText("2")
    mw.px.setText("10000")
    qtbot.wait(50)
    assert "20,000" in mw.lbl_order_notional.text() or "20000" in mw.lbl_order_notional.text()


@respx.mock
def test_ivs_symbol_name_resolves_samsung(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    qre = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/quotations/inquire-price")
    route = respx.get(qre).mock(
        return_value=httpx.Response(200, json={"rt_cd": "0", "output": {"stck_prpr": "70000"}}),
    )

    mw = main_window_tabs
    qp = mw.quote_panel
    mw._tabs.setCurrentWidget(mw.stock_analysis_panel)
    fill_paper_profile_fields(mw)
    qp.sym_edit.setText("삼성전자")
    qtbot.mouseClick(qp.btn_quote_refresh, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: route.called, timeout=5000)
    assert "005930" in str(route.calls[0].request.url)


@respx.mock
def test_ivs_quote_normalizes_short_code_5930(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    qre = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/quotations/inquire-price")
    route = respx.get(qre).mock(
        return_value=httpx.Response(200, json={"rt_cd": "0", "output": {"stck_prpr": "70000"}}),
    )

    mw = main_window_tabs
    qp = mw.quote_panel
    mw._tabs.setCurrentWidget(mw.stock_analysis_panel)
    fill_paper_profile_fields(mw)
    qp.sym_edit.setText("5930")
    qtbot.mouseClick(qp.btn_quote_refresh, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: route.called, timeout=5000)
    assert "005930" in str(route.calls[0].request.url)


@respx.mock
def test_ivs_live_buy_denied_no_http(main_window_tabs, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.No)

    respx.post(f"{BASE_L}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_L)}/uapi/domestic-stock/v1/trading/order-cash$")
    gate = respx.post(ord_re).mock(return_value=httpx.Response(200, json={"rt_cd": "0"}))

    mw = main_window_tabs
    fill_live_profile_fields(mw)
    fill_valid_cano_for_orders(mw)
    mw.sym.setText("005930")
    mw.qty.setText("1")
    mw.px.setText("70000")
    qtbot.mouseClick(mw.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(300)
    assert not gate.called


@respx.mock
def test_ivs_live_buy_confirmed_calls_order(main_window_tabs, qtbot, monkeypatch) -> None:
    _noop_boxes(monkeypatch)
    respx.post(f"{BASE_L}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_L)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=httpx.Response(200, json={"rt_cd": "0"}))

    mw = main_window_tabs
    fill_live_profile_fields(mw)
    fill_valid_cano_for_orders(mw)
    mw.sym.setText("005930")
    mw.qty.setText("1")
    mw.px.setText("70000")
    qtbot.mouseClick(mw.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: order.called, timeout=5000)


def test_ivs_screen_menu_focuses_stock_analysis(main_window_tabs, qtbot) -> None:
    mw = main_window_tabs
    _trigger_screen_menu(mw, "종목 조회")
    assert mw._tabs.currentWidget() is mw.stock_analysis_panel


def test_ivs_settings_dialog_cancel_preserves_kind(main_window_tabs, qtbot, monkeypatch, isolated_home) -> None:
    _noop_boxes(monkeypatch)
    _ = isolated_home
    before = load_gui_settings().startup_profile_kind
    dlg = SettingsDialog(
        main_window_tabs.quick,
        startup_profile_kind=before,
        seed_vault_doc={},
        seed_from_main=None,
    )
    qtbot.addWidget(dlg)
    box = dlg.findChild(QDialogButtonBox)
    cancel_btn = box.button(QDialogButtonBox.StandardButton.Cancel)
    qtbot.mouseClick(cancel_btn, Qt.MouseButton.LeftButton)
    qtbot.wait(100)
    assert load_gui_settings().startup_profile_kind == before

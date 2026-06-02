"""HTS 탭·메뉴 스모크: doc/27-test-matrix TC-GUI-HTS-001~009 근거."""

from __future__ import annotations

from PySide6.QtCore import Qt

from gui_desktop.main import MainWindow


def test_hts_tab_count_and_indexes(main_window_tabs, qtbot) -> None:
    mw: MainWindow = main_window_tabs
    tabs = mw._tabs
    assert tabs is not None
    assert tabs.count() == 7
    expected = (
        mw.dashboard_panel,
        mw.stock_analysis_panel,
        mw.ml_model_panel,
        mw.quick,
        mw.news_panel,
        mw.history_panel,
        mw.order_extras,
    )
    for w in expected:
        assert w is not None
        assert tabs.indexOf(w) >= 0
    assert mw.quote_panel is not None
    assert mw.chart_panel is not None


def test_hts_screen_menu_focuses_tabs(main_window_tabs, qtbot) -> None:
    mw: MainWindow = main_window_tabs
    tabs = mw._tabs
    assert tabs is not None

    def _trigger_clean(text_plain: str) -> None:
        for a in mw._hts_screen_actions:
            cleaned = a.text().replace("&", "")
            if cleaned == text_plain:
                a.trigger()
                return
        raise AssertionError(f"no menu action: {text_plain!r}")

    _trigger_clean("현황 · 잔고")
    assert tabs.currentWidget() is mw.dashboard_panel
    _trigger_clean("종목 조회")
    assert tabs.currentWidget() is mw.stock_analysis_panel
    _trigger_clean("전략/자동매매 준비")
    assert tabs.currentWidget() is mw.ml_model_panel
    _trigger_clean("매매·주문")
    assert tabs.currentWidget() is mw.quick
    _trigger_clean("뉴스·공시")
    assert tabs.currentWidget() is mw.news_panel
    _trigger_clean("주문·체결 내역")
    assert tabs.currentWidget() is mw.history_panel
    _trigger_clean("주문 조회")
    assert tabs.currentWidget() is mw.order_extras


def test_dashboard_balance_button_calls_quick_on_balance(main_window_tabs, qtbot, monkeypatch) -> None:
    mw: MainWindow = main_window_tabs
    assert mw.dashboard_panel is not None
    called: list[int] = []
    monkeypatch.setattr(mw.quick, "on_balance", lambda: called.append(1))
    mw.dashboard_panel._cano.setText("12345678")
    mw.dashboard_panel._prdt.setText("01")
    qtbot.mouseClick(mw.dashboard_panel.btn_balance, Qt.MouseButton.LeftButton)
    assert called == [1]

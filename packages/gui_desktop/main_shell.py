"""도킹/탭을 갖춘 메인 창 골격. 실제 MVP 위젯은 TradingQuickPanel 이 담당."""

from __future__ import annotations

import os

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMainWindow, QMessageBox, QTabWidget

from gui_desktop.chart_panel import ChartPanel
from gui_desktop.gui_settings import load_gui_settings
from gui_desktop.hts_environment_dialog import HtsEnvironmentDialog
from gui_desktop.order_extras_panel import OrderExtrasPanel
from gui_desktop.quote_panel import QuotePanel
from gui_desktop.trading_quick_panel import TradingQuickPanel
from kis_core.ws_optional import KisRealtimeHub


class MainShell(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("KIS Trader — Manual / HTS")
        gs0 = load_gui_settings()
        self.quick = TradingQuickPanel(self)

        self._hub = KisRealtimeHub()
        self.quote_panel: QuotePanel | None = None
        self.chart_panel: ChartPanel | None = None
        self.order_extras: OrderExtrasPanel | None = None

        tabbed_shell = gs0.hts_use_tabbed_shell and os.environ.get("AST_GUI_TABBED") != "0"

        if tabbed_shell:
            self._tabs = QTabWidget(self)
            self.quote_panel = QuotePanel(self.quick, self)
            self.chart_panel = ChartPanel(self.quick, self)
            self.order_extras = OrderExtrasPanel(self.quick, self)
            self._tabs.addTab(self.quick, "빠른 매매")
            self._tabs.addTab(self.quote_panel, "시세 · REST Tier_A")
            self._tabs.addTab(self.chart_panel, "차트 · Tier_C")
            self._tabs.addTab(self.order_extras, "매매 고도화")
            self.setCentralWidget(self._tabs)
            self._tabs.currentChanged.connect(self._maybe_lazy_chart)
        else:
            self._tabs = None
            self.setCentralWidget(self.quick)

        self._build_menus()
        self.statusBar().showMessage(self._hub.status_line())

    def _maybe_lazy_chart(self, index: int) -> None:
        if self.chart_panel is None or self._tabs is None:
            return
        if self._tabs.widget(index) is self.chart_panel:
            self.chart_panel.lazy_init_when_shown_first_time()

    def _build_menus(self) -> None:
        m_file = self.menuBar().addMenu("파일(&F)")
        act_ping = QAction("연결 테스트(토큰)", self)
        act_ping.triggered.connect(self.quick.on_ping_token)
        m_file.addAction(act_ping)
        act_close = QAction("종료(&X)", self)
        act_close.triggered.connect(self.close)
        m_file.addAction(act_close)

        env = self.menuBar().addMenu("환경(&O)")
        act_set = QAction("설정… (자격·볼트)", self)
        act_set.triggered.connect(self.quick.open_settings)
        env.addAction(act_set)
        act_hts = QAction("HTS 환경…", self)
        act_hts.triggered.connect(self._open_hts_env)
        env.addAction(act_hts)

        help_m = self.menuBar().addMenu("도움말(&H)")
        act_about_ops = QAction("운영 유의사항…", self)
        act_about_ops.triggered.connect(self._show_ops_hint)
        help_m.addAction(act_about_ops)

    def _open_hts_env(self) -> None:
        dlg = HtsEnvironmentDialog(self, on_saved=lambda: self.quick.reload_gui_settings())
        dlg.exec()

    def _show_ops_hint(self) -> None:
        QMessageBox.information(
            self,
            "운영 유의사항",
            "자세한 내용은 설치 경로 또는 저장소의 doc/10-operational-notes-ko.md 를 열어보세요.\n\n"
            "실전 거래 위험 및 API 약관 준수는 사용자 책임입니다.",
        )

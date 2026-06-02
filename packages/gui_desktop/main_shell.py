"""도킹/탭을 갖춘 메인 창 골격. 실제 MVP 위젯은 TradingQuickPanel 이 담당."""

from __future__ import annotations

import os

from PySide6.QtGui import QAction, QActionGroup
from PySide6.QtWidgets import QMainWindow, QMessageBox, QTabWidget, QWidget

from gui_desktop.chart_panel import ChartPanel
from gui_desktop.gui_settings import load_gui_settings
from gui_desktop.history_pn_placeholder import HistoryPnPlaceholder
from gui_desktop.kis_api_hub_panel import KisApiHubPanel
from gui_desktop.hts_dashboard_panel import HtsDashboardPanel
from gui_desktop.hts_environment_dialog import HtsEnvironmentDialog
from gui_desktop.ml_model_panel import MLModelPanel
from gui_desktop.news_disclosure_placeholder import NewsDisclosurePlaceholder
from gui_desktop.order_extras_panel import OrderExtrasPanel
from gui_desktop.quote_panel import QuotePanel
from gui_desktop.stock_analysis_panel import StockAnalysisPanel
from gui_desktop.trading_quick_panel import TradingQuickPanel
from kis_core.config import ProfileKind
from kis_core.ws_optional import KisRealtimeHub
from trading_modes.adapters.kis_quote import KisQuotePort
from yst_ui.tier_footer import TierFooter


class MainShell(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("KIS Trader — Manual / HTS")
        gs0 = load_gui_settings()
        self.quick = TradingQuickPanel(self)

        def _on_ws_rest_poll() -> None:
            self.quick.refresh_tier_footer()

        self._hub = KisRealtimeHub(on_rest_poll=_on_ws_rest_poll)
        self._quote_port = KisQuotePort(hub=self._hub)
        self._tier_footer = TierFooter()
        self.dashboard_panel: HtsDashboardPanel | None = None
        self.stock_analysis_panel: StockAnalysisPanel | None = None
        self.quote_panel: QuotePanel | None = None
        self.chart_panel: ChartPanel | None = None
        self.news_panel: NewsDisclosurePlaceholder | None = None
        self.history_panel: HistoryPnPlaceholder | None = None
        self.order_extras: OrderExtrasPanel | None = None
        self.ml_model_panel: MLModelPanel | None = None
        self.kis_hub_panel: KisApiHubPanel | None = None
        self._hts_screen_actions: list[QAction] = []
        self._act_profile_paper: QAction | None = None
        self._act_profile_live: QAction | None = None

        tabbed_shell = gs0.hts_use_tabbed_shell and os.environ.get("AST_GUI_TABBED") != "0"

        if tabbed_shell:
            self._tabs = QTabWidget(self)
            self.dashboard_panel = HtsDashboardPanel(self.quick, self)
            self.stock_analysis_panel = StockAnalysisPanel(self.quick, self)
            self.quote_panel = self.stock_analysis_panel.quote_panel
            self.chart_panel = self.stock_analysis_panel.chart_panel
            self.news_panel = NewsDisclosurePlaceholder(self.quick, self)
            self.history_panel = HistoryPnPlaceholder(self.quick, self)
            self.order_extras = OrderExtrasPanel(self.quick, self)
            self.ml_model_panel = MLModelPanel(self.quick, self)
            self.kis_hub_panel = KisApiHubPanel(self, self.quick, self)
            self.quick.attach_home_dashboard(self.dashboard_panel)
            order = (
                (self.dashboard_panel, "현황"),
                (self.stock_analysis_panel, "종목 조회"),
                (self.kis_hub_panel, "KIS 기능"),
                (self.ml_model_panel, "전략/자동매매 준비"),
                (self.quick, "매매·주문"),
                (self.news_panel, "뉴스·공시"),
                (self.history_panel, "주문·체결 내역"),
                (self.order_extras, "주문 조회"),
            )
            for pane, title in order:
                self._tabs.addTab(pane, title)
            self.setCentralWidget(self._tabs)
            self._tabs.currentChanged.connect(self._maybe_lazy_chart)
        else:
            self._tabs = None
            self.setCentralWidget(self.quick)

        self._build_menus()
        self.quick.attach_quote_port(self._quote_port, self._tier_footer)
        self.statusBar().addPermanentWidget(self._tier_footer, 1)
        self._tier_footer.set_tier("A", detail=self._hub.status_line())

    def _focus_tab(self, w: QWidget) -> None:
        if self._tabs is None:
            return
        i = self._tabs.indexOf(w)
        if i >= 0:
            self._tabs.setCurrentIndex(i)

    def _maybe_lazy_chart(self, index: int) -> None:
        if self.chart_panel is None or self._tabs is None:
            return
        page = self._tabs.widget(index)
        if page is self.stock_analysis_panel:
            self.chart_panel.lazy_init_when_shown_first_time()

    def _build_menus(self) -> None:
        m_file = self.menuBar().addMenu("파일(&F)")
        act_ping = QAction("증권사 연결 확인", self)
        act_ping.triggered.connect(self.quick.on_ping_token)
        m_file.addAction(act_ping)
        act_close = QAction("종료(&X)", self)
        act_close.triggered.connect(self.close)
        m_file.addAction(act_close)

        acc = self.menuBar().addMenu("계좌(&A)")
        act_to_home = QAction("현황·통합잔고로 이동", self)
        act_to_home.setToolTip("잔고 테이블과 지수 요약이 있는 탭으로 전환합니다.")
        act_to_home.triggered.connect(self._focus_home_for_balance)
        acc.addAction(act_to_home)
        act_ccld = QAction("당일 주문·체결 조회…", self)
        act_ccld.setToolTip("주문 조회 탭에서 오늘 주문·체결·미체결을 조회합니다.")
        act_ccld.triggered.connect(self._focus_order_extras_and_inquire)
        acc.addAction(act_ccld)

        env = self.menuBar().addMenu("환경(&O)")
        act_set = QAction("설정… (계좌·로그인 정보)", self)
        act_set.triggered.connect(lambda: self.quick.open_settings())
        env.addAction(act_set)
        act_hts = QAction("화면·차트 옵션…", self)
        act_hts.triggered.connect(self._open_hts_env)
        env.addAction(act_hts)

        help_m = self.menuBar().addMenu("도움말(&H)")
        act_screen_help = QAction("화면 안내 · 시세와 차트", self)
        act_screen_help.triggered.connect(self._show_screen_guide)
        help_m.addAction(act_screen_help)
        act_about_ops = QAction("운영 유의사항…", self)
        act_about_ops.triggered.connect(self._show_ops_hint)
        help_m.addAction(act_about_ops)

        m_prof = self.menuBar().addMenu("투자 구분(&P)")
        grp = QActionGroup(self)
        grp.setExclusive(True)
        self._act_profile_paper = QAction("모의투자", self, checkable=True)
        self._act_profile_live = QAction("실전투자", self, checkable=True)
        grp.addAction(self._act_profile_paper)
        grp.addAction(self._act_profile_live)
        self._act_profile_paper.triggered.connect(lambda *_: self.quick.set_profile_kind(ProfileKind.PAPER.value))
        self._act_profile_live.triggered.connect(lambda *_: self.quick.set_profile_kind(ProfileKind.LIVE.value))
        m_prof.addAction(self._act_profile_paper)
        m_prof.addAction(self._act_profile_live)
        self.quick.profile.currentTextChanged.connect(self._sync_profile_menu_checks)
        self._sync_profile_menu_checks()

        if self._tabs is not None:
            scr = self.menuBar().addMenu("화면(&V)")
            nav: list[tuple[str, QWidget, str]] = []
            if self.dashboard_panel is not None:
                nav.append(("현황 · 잔고", self.dashboard_panel, "잔고와 시장 요약"))
            if self.stock_analysis_panel is not None:
                nav.append(
                    (
                        "종목 조회",
                        self.stock_analysis_panel,
                        "시세와 차트",
                    ),
                )
            if self.kis_hub_panel is not None:
                nav.append(("KIS 기능", self.kis_hub_panel, "OpenAPI 전체 목록·화면 매핑"))
            if self.ml_model_panel is not None:
                nav.append(("전략/자동매매 준비", self.ml_model_panel, "전략 검토와 데모 학습"))
            nav.append(("매매·주문", self.quick, "주문 입력"))
            if self.news_panel is not None:
                nav.append(("뉴스·공시", self.news_panel, "종목 뉴스와 DART 공시"))
            if self.history_panel is not None:
                nav.append(("주문·체결 내역", self.history_panel, "주문·조회 이력"))
            if self.order_extras is not None:
                nav.append(("주문 조회", self.order_extras, "체결·미체결 조회"))
            for label, pane, tip in nav:
                act = QAction(label, self)
                act.setToolTip(tip)
                act.setStatusTip(tip)
                act.triggered.connect(lambda *args, w=pane: self._focus_tab(w))
                scr.addAction(act)
                self._hts_screen_actions.append(act)

    def _sync_profile_menu_checks(self, *_args: object) -> None:
        pp = self._act_profile_paper
        lp = self._act_profile_live
        if pp is None or lp is None:
            return
        pp.blockSignals(True)
        lp.blockSignals(True)
        k = self.quick.current_profile_kind()
        pp.setChecked(k == ProfileKind.PAPER.value)
        lp.setChecked(k == ProfileKind.LIVE.value)
        pp.blockSignals(False)
        lp.blockSignals(False)

    def _focus_home_for_balance(self) -> None:
        if self.dashboard_panel is not None:
            self._focus_tab(self.dashboard_panel)

    def _focus_order_extras_and_inquire(self) -> None:
        if self.order_extras is None:
            return
        self._focus_tab(self.order_extras)
        fn = getattr(self.order_extras, "run_daily_inquiry", None)
        if callable(fn):
            fn()

    def _open_hts_env(self) -> None:
        dlg = HtsEnvironmentDialog(self, on_saved=lambda: self.quick.reload_gui_settings())
        dlg.exec()

    def _show_screen_guide(self) -> None:
        QMessageBox.information(
            self,
            "시세와 차트",
            "◆ 종목 조회 화면\n"
            "  · 위쪽: 증권 계정과 연결해 조회하는 현재가 정보입니다.\n"
            "  · 아래쪽: 같은 종목 또는 코스피·코스닥 지수의 흐름을 참고용으로 보여 줍니다.\n"
            "조회한 종목은 주문, 뉴스, 공시 화면에도 이어집니다.\n\n"
            "◆ 매매·주문\n"
            "  주문할 종목 번호가 위쪽 차트 안내와 같은지 확인해 주세요.",
        )

    def _show_ops_hint(self) -> None:
        QMessageBox.information(
            self,
            "운영 유의사항",
            "상세한 실행·보안 안내는 프로그램 안내 문서를 참고해 주세요.\n\n"
            "실제 돈이 오가는 거래의 위험과 증권사 약관 준수는 이용자 본인 책임입니다.",
        )

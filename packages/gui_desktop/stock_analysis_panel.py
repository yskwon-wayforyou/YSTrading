"""종목 시세 검색과 추세 차트를 한 사용자 흐름으로 묶는다."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QSplitter, QVBoxLayout, QWidget

from gui_desktop.chart_panel import ChartPanel
from gui_desktop.quote_panel import QuotePanel

if TYPE_CHECKING:
    from gui_desktop.trading_quick_panel import TradingQuickPanel


class StockAnalysisPanel(QWidget):
    """상단: 시세 조회 · 하단: 같은 종목 또는 지수의 추세 차트."""

    def __init__(self, quick: TradingQuickPanel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._quick = quick
        root = QVBoxLayout(self)
        intro = QLabel(
            "<p><b>이 화면에서 하는 일</b></p>"
            "<ul>"
            "<li><b>위쪽</b> — 종목 번호 또는 이름으로 <b>현재가·등락 등</b>을 봅니다.</li>"
            "<li><b>아래쪽</b> — <b>가격 추세 그래프</b>입니다. "
            "<b>종목</b>은 참고용 연습 데이터와 함께 보여 주며, "
            "<b>코스피·코스닥</b>은 공개 지표를 모아 간단히 그린 줄입니다 "
            "(증권사 HTS 실시간 차트와 동일하지 않습니다).</li>"
            "</ul>"
            "<small>호가 속도급 초단위 그래프는 이 앱의 범위를 벗어납니다.</small>"
        )
        intro.setWordWrap(True)
        intro.setTextFormat(Qt.TextFormat.RichText)
        root.addWidget(intro)

        self.quote_panel = QuotePanel(quick, self)
        self.chart_panel = ChartPanel(quick, self)

        split = QSplitter(Qt.Orientation.Vertical)
        split.addWidget(self.quote_panel)
        split.addWidget(self.chart_panel)
        split.setStretchFactor(0, 2)
        split.setStretchFactor(1, 3)
        root.addWidget(split, stretch=1)

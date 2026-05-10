"""향후 미체결·정정·취소·당일 체결 TR 연동 위한 플레이스홀더 패널."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtWidgets import QLabel, QTextBrowser, QVBoxLayout, QWidget

if TYPE_CHECKING:
    from gui_desktop.trading_quick_panel import TradingQuickPanel


class OrderExtrasPanel(QWidget):
    def __init__(self, _quick: TradingQuickPanel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        ly = QVBoxLayout(self)
        ly.addWidget(
            QLabel(
                "확장 메뉴: 미체결·정정·취소·당일내역 패널 (KIS TR 확장 필요)\n"
                "실전 주문은 기존「빠른 매매」탭 게이트(확인·감사 로그)를 그대로 사용합니다.",
            ),
        )
        tb = QTextBrowser()
        tb.setPlainText(
            "설계 참고 문서:\n"
            "- doc/11-hts-ui-and-features-ko.md\n"
            "- doc/03-kis-integration.md (TR 목록 포털 대조)\n"
            "kis_core 의 tr_registry 에 주문 성격별 TR 매핑을 추가한 뒤 이 패널에 테이블·버튼을 붙입니다.\n",
        )
        ly.addWidget(tb)

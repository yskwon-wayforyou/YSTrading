"""신한·삼성·한국증권 HTS 공통에 가까운 ‘주문·체결 확인’ 기능 — KIS inquire-daily-ccld."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDateEdit,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import gui_desktop.async_util as _async_gui
from gui_desktop.daily_order_summary import summarize_daily_ccld_for_table
from kis_core.client import KisHttpClient
from kis_core.domestic.daily_ccld import inquire_daily_order_conclusion
from kis_core.errors import ProfileMismatchError

if TYPE_CHECKING:
    from gui_desktop.trading_quick_panel import TradingQuickPanel


_CCLD_CHOICES: list[tuple[str, str]] = [
    ("전체 주문·체결", "00"),
    ("체결된 것만", "01"),
    ("미체결만", "02"),
]


class OrderExtrasPanel(QWidget):
    """당일(또는 기간) 주문·체결·미체결 조회."""

    def __init__(self, quick: TradingQuickPanel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._quick = quick

        ly = QVBoxLayout(self)

        banner = QLabel(
            "<p><b>주문 조회 — 당일 주문·체결</b></p>"
            "<p>"
            "한국투자증권 계좌의 <b>접수·체결·미체결 상태</b>를 확인합니다. "
            "매매·주문 화면에 저장된 계좌번호와 투자 구분을 그대로 사용합니다."
            "</p>"
            "<small>증권사 앱 또는 HTS와 금액·수량이 다르면 공식 채널을 우선하세요.</small>"
        )
        banner.setWordWrap(True)
        ly.addWidget(banner)

        filt = QHBoxLayout()
        filt.addWidget(QLabel("체결 구분"))
        self._cmb_ccld = QComboBox()
        self._cmb_ccld.addItems([t[0] for t in _CCLD_CHOICES])
        filt.addWidget(self._cmb_ccld)

        filt.addWidget(QLabel("조회 시작"))
        self._dt_start = QDateEdit()
        self._dt_start.setCalendarPopup(True)
        self._dt_start.setDate(QDate.currentDate())
        filt.addWidget(self._dt_start)

        filt.addWidget(QLabel("조회 종료"))
        self._dt_end = QDateEdit()
        self._dt_end.setCalendarPopup(True)
        self._dt_end.setDate(QDate.currentDate())
        filt.addWidget(self._dt_end)

        self._btn_go = QPushButton("조회 실행")
        self._btn_go.setObjectName("orderExtrasDailyInquireBtn")
        self._btn_go.setToolTip("매매 탭 계좌번호·모드와 연동해 조회합니다.")
        self._btn_go.clicked.connect(self.run_daily_inquiry)
        filt.addWidget(self._btn_go)
        filt.addStretch(1)
        ly.addLayout(filt)

        split = QSplitter(Qt.Orientation.Vertical)
        self._tbl = QTableWidget(0, 11)
        self._tbl.setObjectName("orderExtrasDailyCcldTable")
        self._tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        split.addWidget(self._tbl)

        raw = QLabel("상세 응답(문제 확인용)")
        split.addWidget(raw)
        self._raw_preview = QTextEdit()
        self._raw_preview.setReadOnly(True)
        self._raw_preview.setMaximumHeight(220)
        self._raw_preview.setPlaceholderText("조회 후 상세 응답 일부가 여기 표시됩니다.")
        split.addWidget(self._raw_preview)
        split.setStretchFactor(0, 2)
        ly.addWidget(split, stretch=1)

    def ccld_dvsn_value(self) -> str:
        i = max(0, min(self._cmb_ccld.currentIndex(), len(_CCLD_CHOICES) - 1))
        return _CCLD_CHOICES[i][1]

    def run_daily_inquiry(self) -> None:
        """메뉴·버튼 공용 진입점."""

        cano = self._quick.cano.text().strip()
        prdt = self._quick.acnt_prdt.text().strip() or "01"
        if len(cano) != 8 or not cano.isdigit():
            QMessageBox.warning(self, "계좌번호", "8자리 계좌번호가 필요합니다.")
            return
        if len(prdt) != 2 or not prdt.isdigit():
            QMessageBox.warning(self, "상품코드", "2자리 상품코드가 필요합니다.")
            return

        start_dt = self._dt_start.date().toString("yyyyMMdd")
        end_dt = self._dt_end.date().toString("yyyyMMdd")
        ccd = self.ccld_dvsn_value()

        try:
            prof = self._quick.build_kis_profile()
            prof.validate_host_alignment(relaxed=False)

            async def doit() -> dict:
                async with KisHttpClient(prof) as cli:
                    return await inquire_daily_order_conclusion(
                        cli,
                        cano=cano,
                        acnt_prdt_cd=prdt,
                        start_date=start_dt,
                        end_date=end_dt,
                        ccld_dvsn=ccd,
                    )

            api = _async_gui.run_blocking(doit())
            self._quick.audit_external(
                "daily_ccld_ok",
                {"ccld_dvsn": ccd, "start": start_dt, "end": end_dt, "preview": str(api)[:2000]},
            )
            hdr, rows = summarize_daily_ccld_for_table(api)
            self._tbl.setColumnCount(len(hdr))
            self._tbl.setHorizontalHeaderLabels(hdr)
            self._tbl.setRowCount(0)
            for row in rows:
                r = self._tbl.rowCount()
                self._tbl.insertRow(r)
                for c, val in enumerate(row):
                    it = QTableWidgetItem(val)
                    it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    self._tbl.setItem(r, c, it)
            self._raw_preview.setPlainText(json.dumps(api, ensure_ascii=False, indent=2)[:12000])
            QMessageBox.information(self, "조회", "표를 갱신했습니다.")
        except ProfileMismatchError as exc:
            QMessageBox.critical(self, "프로필", str(exc))
        except Exception as exc:
            self._quick.audit_external("daily_ccld_failed", {"error": str(exc)})
            QMessageBox.critical(self, "조회 오류", str(exc))

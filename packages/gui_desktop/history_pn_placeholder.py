"""주문·조회 이력 화면(EventStore 기반)."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

if TYPE_CHECKING:
    from gui_desktop.trading_quick_panel import TradingQuickPanel


class HistoryPnPlaceholder(QWidget):
    PREFIX_FILTER = {"전체": "", "주문": "order_", "조회": "qt_", "진단": "diag_"}
    EVENT_LABELS = {
        "connection_ok": "증권사 연결 확인",
        "connection_failed": "증권사 연결 실패",
        "balance_ok": "잔고 조회",
        "balance_failed": "잔고 조회 실패",
        "quote_rest_ok": "시세 조회",
        "quote_rest_failed": "시세 조회 실패",
        "order_response": "주문 접수 응답",
        "order_failed": "주문 실패",
        "daily_ccld_ok": "주문·체결 조회",
        "daily_ccld_failed": "주문·체결 조회 실패",
        "news_lookup_ok": "뉴스 조회",
        "news_lookup_failed": "뉴스 조회 실패",
        "dart_lookup_ok": "DART 공시 조회",
        "dart_lookup_failed": "DART 공시 조회 실패",
    }

    def __init__(
        self,
        quick: TradingQuickPanel | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._quick = quick
        lay = QVBoxLayout(self)
        lay.addWidget(
            QLabel(
                "<b>주문·체결 내역</b><br>"
                "<small>"
                "주문 접수, 체결 조회, 잔고·시세 조회 결과를 사용자가 이해하기 쉬운 요약으로 보여 줍니다. "
                "문제 분석용 원문은 필요할 때만 확인하세요."
                "</small>",
            ),
        )
        filt = QHBoxLayout()
        filt.addWidget(QLabel("필터"))
        self.cb = QComboBox()
        self.cb.addItems(list(HistoryPnPlaceholder.PREFIX_FILTER))
        filt.addWidget(self.cb)
        self.btn = QPushButton("새로고침")
        self.btn.clicked.connect(self.refresh)
        filt.addWidget(self.btn)
        filt.addStretch(1)
        lay.addLayout(filt)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["시각", "투자 구분", "내역", "요약"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        lay.addWidget(self.table)

        self.cb.currentIndexChanged.connect(lambda _i: self.refresh())
        lay.addStretch(1)

        if quick is None:
            self.btn.setEnabled(False)
        else:
            self.refresh()

    def refresh(self) -> None:
        if self._quick is None:
            return
        label = self.cb.currentText()
        prefix_kind = HistoryPnPlaceholder.PREFIX_FILTER.get(label, "")
        rows_raw = self._quick.recent_trading_events(limit=200)
        events = list(reversed(rows_raw))

        def _orderish(ev_type: str) -> bool:
            return ev_type.startswith("order") or ev_type.startswith("daily_ccld")

        def _quoteish(ev_type: str) -> bool:
            return (
                ev_type.startswith("quote")
                or ev_type.startswith("balance")
                or ev_type.startswith("news")
                or ev_type.startswith("dart")
                or ev_type == "connection_ok"
            )

        if prefix_kind == "":
            display = events
        elif prefix_kind == "order_":
            display = [e for e in events if _orderish(e.event_type)]
        elif prefix_kind == "qt_":
            display = [e for e in events if _quoteish(e.event_type)]
        elif prefix_kind == "diag_":
            display = [e for e in events if not _orderish(e.event_type) and not _quoteish(e.event_type)]
        else:
            display = events
        self.table.setRowCount(0)
        for ev in display[-160:]:
            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(ev.ts_utc))
            self.table.setItem(r, 1, QTableWidgetItem(ev.profile))
            kind_item = QTableWidgetItem(self._event_label(ev.event_type))
            kind_item.setData(Qt.ItemDataRole.UserRole, ev.event_type)
            self.table.setItem(r, 2, kind_item)
            self.table.setItem(r, 3, QTableWidgetItem(self._payload_summary(ev.event_type, ev.payload)))

    @classmethod
    def _event_label(cls, event_type: str) -> str:
        return cls.EVENT_LABELS.get(event_type, "앱 기록")

    @staticmethod
    def _payload_summary(event_type: str, payload: object) -> str:
        if not isinstance(payload, dict):
            return str(payload)[:900]
        if event_type.startswith("quote"):
            symbol = payload.get("symbol") or payload.get("FID_INPUT_ISCD")
            price = payload.get("price") or payload.get("stck_prpr") or payload.get("STCK_PRPR")
            parts = []
            if symbol:
                parts.append(f"종목 {symbol}")
            if price:
                parts.append(f"현재가 {price}")
            return ", ".join(parts) or "시세 조회 결과"
        if event_type.startswith("balance"):
            if "failed" in event_type:
                return str(payload.get("error", "잔고 조회 실패"))
            return "잔고 조회 결과를 현황 화면에 반영했습니다."
        if event_type.startswith("daily_ccld"):
            if "failed" in event_type:
                return str(payload.get("error", "주문·체결 조회 실패"))
            return f"{payload.get('start', '')}~{payload.get('end', '')} 주문·체결 조회"
        if event_type.startswith("order"):
            if "failed" in event_type:
                return str(payload.get("error", "주문 실패"))
            return "주문 접수 응답을 받았습니다."
        if event_type.startswith("news") or event_type.startswith("dart"):
            if "failed" in event_type:
                return str(payload.get("error", "조회 실패"))
            return f"종목 {payload.get('symbol', '')} · {payload.get('count', 0)}건"
        return json.dumps(payload, ensure_ascii=False)[:900]

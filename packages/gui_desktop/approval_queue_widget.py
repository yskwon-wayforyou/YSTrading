"""AI 매매 승인 대기열 — UC-006."""

from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

if TYPE_CHECKING:
    from gui_desktop.trading_quick_panel import TradingQuickPanel


class ApprovalQueueWidget(QWidget):
    def __init__(self, quick: TradingQuickPanel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._quick = quick
        lay = QVBoxLayout(self)
        intro = QLabel(
            "AI가 제안한 매매는 자동 실행되지 않습니다. "
            "아래 목록에서 승인·거절한 뒤 주문 탭에서 실행하세요."
        )
        intro.setWordWrap(True)
        lay.addWidget(intro)

        self._table = QTableWidget(0, 4)
        self._table.setHorizontalHeaderLabels(["요청 ID", "방향", "신뢰도", "모델"])
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        lay.addWidget(self._table)

        row = QHBoxLayout()
        self._btn_demo = QPushButton("연습용 AI 매매 제안")
        self._btn_demo.clicked.connect(self._on_demo_proposal)
        row.addWidget(self._btn_demo)
        self._btn_refresh = QPushButton("목록 새로고침")
        self._btn_refresh.clicked.connect(self.refresh)
        row.addWidget(self._btn_refresh)
        self._btn_approve = QPushButton("승인")
        self._btn_approve.clicked.connect(self._on_approve)
        row.addWidget(self._btn_approve)
        self._btn_reject = QPushButton("거절")
        self._btn_reject.clicked.connect(self._on_reject)
        row.addWidget(self._btn_reject)
        lay.addLayout(row)

    def refresh(self) -> None:
        pending = self._quick.orchestrator.approval_gate.list_pending()
        self._table.setRowCount(len(pending))
        for r, item in enumerate(pending):
            rid = str(item.request_id)
            short = rid[:8]
            id_item = QTableWidgetItem(short)
            id_item.setData(Qt.ItemDataRole.UserRole, rid)
            self._table.setItem(r, 0, id_item)
            self._table.setItem(r, 1, QTableWidgetItem(item.proposal.side))
            self._table.setItem(r, 2, QTableWidgetItem(f"{item.proposal.confidence:.0%}"))
            self._table.setItem(r, 3, QTableWidgetItem(item.proposal.model_version))

    def _selected_request_id(self) -> UUID | None:
        row = self._table.currentRow()
        if row < 0:
            return None
        item = self._table.item(row, 0)
        if item is None:
            return None
        raw = item.data(Qt.ItemDataRole.UserRole)
        if not raw:
            return None
        return UUID(str(raw))

    def _on_demo_proposal(self) -> None:
        ok = self._quick.request_demo_ai_proposal()
        if ok:
            self.refresh()
            QMessageBox.information(self, "AI 제안", "승인 대기 목록에 연습용 제안을 추가했습니다.")
        else:
            QMessageBox.warning(self, "AI 제안", "제안을 만들지 못했습니다.")

    def _on_approve(self) -> None:
        rid = self._selected_request_id()
        if rid is None:
            QMessageBox.warning(self, "승인", "승인할 행을 선택하세요.")
            return
        if self._quick.approve_ai_request(rid):
            self.refresh()
            QMessageBox.information(self, "승인", "제안을 승인했습니다. 감사 로그에 기록됩니다.")
        else:
            QMessageBox.warning(self, "승인", "승인할 수 없습니다(만료 또는 이미 처리됨).")

    def _on_reject(self) -> None:
        rid = self._selected_request_id()
        if rid is None:
            QMessageBox.warning(self, "거절", "거절할 행을 선택하세요.")
            return
        if self._quick.reject_ai_request(rid, reason="user_rejected_gui"):
            self.refresh()
            QMessageBox.information(self, "거절", "제안을 거절했습니다.")
        else:
            QMessageBox.warning(self, "거절", "거절할 수 없습니다(만료 또는 이미 처리됨).")

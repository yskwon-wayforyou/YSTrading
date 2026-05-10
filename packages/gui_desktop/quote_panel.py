"""Tier_A 현재가 REST 요약 패널."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import gui_desktop.async_util as _async_gui
from kis_core.client import KisHttpClient
from kis_core.domestic.quote_rest import inquire_price_snapshot
from kis_core.errors import ProfileMismatchError

if TYPE_CHECKING:
    from gui_desktop.trading_quick_panel import TradingQuickPanel


class QuotePanel(QWidget):
    def __init__(self, quick: TradingQuickPanel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._quick = quick
        lay = QVBoxLayout(self)
        badge = QLabel("데이터 소스 배지: Tier_A (한국투자 REST 현재가) — 초단타 호가 아님")
        badge.setWordWrap(True)
        lay.addWidget(badge)
        row = QHBoxLayout()
        row.addWidget(QLabel("종목코드"))
        self.sym_edit = QLineEdit(quick.sym.text())
        row.addWidget(self.sym_edit)
        self.btn_quote_refresh = QPushButton("시세 조회")
        self.btn_quote_refresh.clicked.connect(self.on_refresh_quote)
        row.addWidget(self.btn_quote_refresh)
        lay.addLayout(row)

        self._table = QTableWidget(0, 2)
        self._table.setHorizontalHeaderLabels(["필드", "값"])
        self._table.horizontalHeader().setStretchLastSection(True)
        lay.addWidget(self._table)

    def on_refresh_quote(self) -> None:
        sym = self.sym_edit.text().strip()
        if len(sym) < 6:
            QMessageBox.warning(self, "종목코드", "6자리 이상 종목 코드를 입력하세요.")
            return
        try:
            prof = self._quick.build_kis_profile()
            prof.validate_host_alignment(relaxed=False)

            async def doit() -> dict:
                async with KisHttpClient(prof) as cli:
                    return await inquire_price_snapshot(cli, symbol=sym)

            out = _async_gui.run_blocking(doit())
            self._quick.audit_external("quote_rest_ok", {"symbol": sym, "preview": str(out)[:1500]})
            self._fill_table(out)
            QMessageBox.information(self, "시세", "조회했습니다 — 감사 로그를 확인하세요.")
        except ProfileMismatchError as exc:
            QMessageBox.critical(self, "프로필", str(exc))
        except Exception as exc:
            self._quick.audit_external("quote_rest_failed", {"symbol": sym, "error": str(exc)})
            QMessageBox.critical(self, "시세", str(exc))

    def _fill_table(self, out: dict) -> None:
        self._table.setRowCount(0)
        out_obj = out.get("output") if isinstance(out.get("output"), dict) else out
        if not isinstance(out_obj, dict):
            self._append_row("raw", json.dumps(out, ensure_ascii=False)[:2000])
            return
        for k, v in sorted(out_obj.items(), key=lambda x: str(x[0]))[:40]:
            self._append_row(str(k), str(v))

    def _append_row(self, k: str, v: str) -> None:
        r = self._table.rowCount()
        self._table.insertRow(r)
        self._table.setItem(r, 0, QTableWidgetItem(k))
        it = QTableWidgetItem(v)
        it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self._table.setItem(r, 1, it)

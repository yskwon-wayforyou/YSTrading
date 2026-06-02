"""KIS OpenAPI 전체 카탈로그 탐색 · 화면 매핑 · 미구현 API 안내."""

from __future__ import annotations

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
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

from gui_desktop.kis_catalog_loader import KisApiCatalogEntry, load_catalog_entries

_STATUS_LABEL = {
    "implemented": "구현됨",
    "menu_stub": "허브·스텁",
    "catalog_only": "카탈로그",
}


class KisApiHubPanel(QWidget):
    def __init__(self, shell: QWidget, quick: QWidget, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._shell = shell
        self._quick = quick
        self._entries = load_catalog_entries()

        lay = QVBoxLayout(self)
        banner = QLabel(
            "<b>KIS 기능</b> — 한국투자 OpenAPI 샘플 기준 <b>전체 API</b> 목록입니다. "
            "행을 더블클릭하면 연결된 화면으로 이동하거나 공식 문서를 엽니다."
        )
        banner.setWordWrap(True)
        lay.addWidget(banner)

        filt = QHBoxLayout()
        filt.addWidget(QLabel("상품군"))
        self._cat = QComboBox()
        self._cat.addItem("전체", "")
        for c in sorted({e.category for e in self._entries}):
            self._cat.addItem(c.replace("_", " "), c)
        self._cat.currentIndexChanged.connect(self._refill_table)
        filt.addWidget(self._cat)
        filt.addWidget(QLabel("검색"))
        self._search = QLineEdit()
        self._search.setPlaceholderText("API ID 또는 한글 설명")
        self._search.textChanged.connect(self._refill_table)
        filt.addWidget(self._search, stretch=1)
        btn_doc = QPushButton("OPS-006 카탈로그 문서")
        btn_doc.clicked.connect(self._open_ops006)
        filt.addWidget(btn_doc)
        lay.addLayout(filt)

        cols = ["상태", "상품군", "API ID", "앱 화면", "Method", "Path"]
        self._table = QTableWidget(0, len(cols))
        self._table.setHorizontalHeaderLabels(cols)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.doubleClicked.connect(self._on_activate_row)
        lay.addWidget(self._table, stretch=1)

        self._summary = QLabel()
        lay.addWidget(self._summary)
        self._refill_table()

    def _open_ops006(self) -> None:
        from pathlib import Path

        p = Path(__file__).resolve().parents[2] / "docs" / "operations" / "OPS-006-kis-openapi-catalog.md"
        if p.is_file():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(p.resolve())))
        else:
            QMessageBox.information(self, "문서", "OPS-006 문서 경로를 찾지 못했습니다.")

    def _filtered(self) -> list[KisApiCatalogEntry]:
        cat = self._cat.currentData() or ""
        q = self._search.text().strip().lower()
        out = self._entries
        if cat:
            out = [e for e in out if e.category == cat]
        if q:
            out = [
                e
                for e in out
                if q in e.api_id.lower() or q in e.title_ko.lower() or q in e.path.lower()
            ]
        return out

    def _refill_table(self) -> None:
        rows = self._filtered()
        self._table.setRowCount(len(rows))
        impl_n = sum(1 for e in rows if e.status == "implemented")
        for r, e in enumerate(rows):
            vals = [
                _STATUS_LABEL.get(e.status, e.status),
                e.category,
                e.api_id,
                e.screen,
                e.method or "—",
                e.path or "—",
            ]
            for c, txt in enumerate(vals):
                item = QTableWidgetItem(txt)
                if c == 0 and e.status == "implemented":
                    item.setForeground(Qt.GlobalColor.darkGreen)
                self._table.setItem(r, c, item)
                item.setData(Qt.ItemDataRole.UserRole, e)
        total_impl = sum(1 for e in self._entries if e.status == "implemented")
        self._summary.setText(
            f"표시 {len(rows)}건 · 구현됨 {impl_n}건 · 전체 {len(self._entries)}건 · 앱 구현 {total_impl}건",
        )

    def _on_activate_row(self, index) -> None:
        item = self._table.item(index.row(), 0)
        if item is None:
            return
        e: KisApiCatalogEntry = item.data(Qt.ItemDataRole.UserRole)
        if e.status == "implemented":
            self._navigate(e.screen)
            return
        msg = (
            f"<b>{e.api_id}</b> ({e.category})<br>"
            f"상태: {_STATUS_LABEL.get(e.status, e.status)}<br>"
            f"예정 화면: {e.screen}<br>"
        )
        if e.path:
            msg += f"Path: <code>{e.path}</code><br>"
        if e.title_ko:
            msg += f"{e.title_ko}<br>"
        msg += f'<a href="{e.official_url}">공식 샘플 코드</a>'
        box = QMessageBox(self)
        box.setWindowTitle("KIS API")
        box.setTextFormat(Qt.TextFormat.RichText)
        box.setText(msg)
        box.setStandardButtons(QMessageBox.StandardButton.Open | QMessageBox.StandardButton.Ok)
        box.button(QMessageBox.StandardButton.Open).setText("브라우저에서 열기")
        if box.exec() == QMessageBox.StandardButton.Open and e.official_url:
            QDesktopServices.openUrl(QUrl(e.official_url))

    def _navigate(self, screen: str) -> None:
        shell = self._shell
        focus = getattr(shell, "_focus_tab", None)
        if not callable(focus):
            return
        if "현황" in screen or "잔고" in screen:
            dp = getattr(shell, "dashboard_panel", None)
            if dp is not None:
                focus(dp)
            return
        if "종목" in screen:
            sp = getattr(shell, "stock_analysis_panel", None)
            if sp is not None:
                focus(sp)
            return
        if "주문 조회" in screen:
            oe = getattr(shell, "order_extras", None)
            if oe is not None:
                focus(oe)
            return
        if "매매" in screen or "주문" in screen:
            focus(self._quick)
            return
        if "연결" in screen:
            ping = getattr(self._quick, "on_ping_token", None)
            if callable(ping):
                ping()

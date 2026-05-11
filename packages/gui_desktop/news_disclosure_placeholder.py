"""종목 뉴스·공시 조회 화면."""

from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import quote_plus

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QAbstractItemView,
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

from gui_desktop.dart_client import (
    ensure_corp_codes,
    fetch_disclosures,
    find_corp_by_stock_code,
    resolve_dart_api_key,
)
from gui_desktop.news_client import fetch_stock_news
from gui_desktop.symbol_resolve import resolve_domestic_symbol_user_input, symbol_display_label

if TYPE_CHECKING:
    from gui_desktop.trading_quick_panel import TradingQuickPanel


class NewsDisclosurePlaceholder(QWidget):
    """선택 종목 기준 뉴스·DART 공시 조회."""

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
                "<b>뉴스 · 공시</b><br>"
                "종목명 또는 종목코드를 입력하면 관련 뉴스와 DART 공시를 앱 안에서 조회합니다. "
                "표의 행을 더블클릭하면 원문 페이지를 엽니다."
            ),
        )
        row = QHBoxLayout()
        row.addWidget(QLabel("종목"))
        self._sym_edit = QLineEdit()
        self._sym_edit.setPlaceholderText("예: 삼성전자, 005930")
        row.addWidget(self._sym_edit)
        self._btn_from_order = QPushButton("현재 선택 종목")
        self._btn_from_order.clicked.connect(self._load_current_symbol)
        row.addWidget(self._btn_from_order)
        lay.addLayout(row)

        btns = QHBoxLayout()
        self._btn_news = QPushButton("뉴스 조회")
        self._btn_news.clicked.connect(self.refresh_news)
        btns.addWidget(self._btn_news)
        self._btn_dart = QPushButton("DART 공시 조회")
        self._btn_dart.clicked.connect(lambda: self.refresh_dart(refresh_codes=False))
        btns.addWidget(self._btn_dart)
        self._btn_dart_refresh = QPushButton("DART 회사목록 갱신 후 조회")
        self._btn_dart_refresh.clicked.connect(lambda: self.refresh_dart(refresh_codes=True))
        btns.addWidget(self._btn_dart_refresh)
        self._btn_open = QPushButton("웹 검색으로 보조 확인")
        self._btn_open.clicked.connect(self._open_bundle)
        btns.addWidget(self._btn_open)
        btns.addStretch(1)
        lay.addLayout(btns)

        self._lbl_sym = QLabel("시세 조회 또는 주문 화면에서 선택한 종목을 불러올 수 있습니다.")
        self._lbl_sym.setWordWrap(True)
        lay.addWidget(self._lbl_sym)

        self._news_table = QTableWidget(0, 4)
        self._news_table.setHorizontalHeaderLabels(["시각", "출처", "제목", "링크"])
        self._news_table.horizontalHeader().setStretchLastSection(True)
        self._news_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._news_table.itemDoubleClicked.connect(self._open_item_url)
        lay.addWidget(QLabel("뉴스"))
        lay.addWidget(self._news_table, stretch=1)

        self._dart_table = QTableWidget(0, 5)
        self._dart_table.setHorizontalHeaderLabels(["접수일", "회사", "보고서", "제출인", "링크"])
        self._dart_table.horizontalHeader().setStretchLastSection(True)
        self._dart_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._dart_table.itemDoubleClicked.connect(self._open_item_url)
        lay.addWidget(QLabel("DART 공시"))
        lay.addWidget(self._dart_table, stretch=1)

        if quick is None:
            self._btn_open.setEnabled(False)
            self._btn_from_order.setEnabled(False)

    def _current_quick_symbol(self) -> str:
        q = self._quick
        if q is None:
            return ""
        raw = getattr(q, "sym", None)
        return getattr(raw, "text", lambda: "")().strip()

    def _load_current_symbol(self) -> None:
        sym = self._current_quick_symbol()
        if sym:
            self._sym_edit.setText(sym)
            self._lbl_sym.setText(f"현재 선택 종목: {symbol_display_label(sym)}")

    def _resolve_symbol(self) -> tuple[str, str] | None:
        raw = self._sym_edit.text().strip() or self._current_quick_symbol()
        code, err = resolve_domestic_symbol_user_input(raw)
        if err or not code:
            QMessageBox.warning(self, "종목", err or "종목을 확인하세요.")
            return None
        self._sym_edit.setText(code)
        label = symbol_display_label(code)
        self._lbl_sym.setText(f"조회 종목: {label}")
        if self._quick is not None:
            self._quick.sync_symbol_and_price_hint(code, None)
        return code, label

    @staticmethod
    def _set_item(table: QTableWidget, row: int, col: int, text: str, *, url: str = "") -> None:
        item = QTableWidgetItem(text)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        if url:
            item.setData(Qt.ItemDataRole.UserRole, url)
        table.setItem(row, col, item)

    def refresh_news(self) -> None:
        resolved = self._resolve_symbol()
        if resolved is None:
            return
        _code, label = resolved
        try:
            rows = fetch_stock_news(label)
            self._news_table.setRowCount(0)
            for row in rows:
                r = self._news_table.rowCount()
                self._news_table.insertRow(r)
                self._set_item(self._news_table, r, 0, row.published, url=row.url)
                self._set_item(self._news_table, r, 1, row.source, url=row.url)
                self._set_item(self._news_table, r, 2, row.title, url=row.url)
                self._set_item(self._news_table, r, 3, "열기", url=row.url)
            if self._quick is not None:
                self._quick.audit_external("news_lookup_ok", {"symbol": resolved[0], "count": len(rows)})
        except Exception as exc:
            if self._quick is not None:
                self._quick.audit_external("news_lookup_failed", {"symbol": resolved[0], "error": str(exc)})
            QMessageBox.critical(self, "뉴스 조회", str(exc))

    def refresh_dart(self, *, refresh_codes: bool = False) -> None:
        resolved = self._resolve_symbol()
        if resolved is None:
            return
        code, label = resolved
        if not resolve_dart_api_key():
            QMessageBox.warning(
                self,
                "DART API 키",
                "DART_CRTFC_KEY 또는 DART_API_KEY 환경 변수에 OpenDART API 키를 설정해야 합니다.",
            )
            return
        try:
            ensure_corp_codes(refresh=refresh_codes)
            corp = find_corp_by_stock_code(code)
            if corp is None:
                ensure_corp_codes(refresh=True)
                corp = find_corp_by_stock_code(code)
            if corp is None:
                QMessageBox.warning(self, "DART", f"{label}에 해당하는 DART 회사코드를 찾지 못했습니다.")
                return
            rows = fetch_disclosures(corp_code=corp.corp_code)
            self._dart_table.setRowCount(0)
            for row in rows:
                r = self._dart_table.rowCount()
                self._dart_table.insertRow(r)
                self._set_item(self._dart_table, r, 0, row.receipt_date, url=row.url)
                self._set_item(self._dart_table, r, 1, row.corp_name, url=row.url)
                self._set_item(self._dart_table, r, 2, row.report_name, url=row.url)
                self._set_item(self._dart_table, r, 3, row.submitter, url=row.url)
                self._set_item(self._dart_table, r, 4, "열기", url=row.url)
            if self._quick is not None:
                self._quick.audit_external(
                    "dart_lookup_ok",
                    {"symbol": code, "corp": corp.corp_name, "count": len(rows)},
                )
        except Exception as exc:
            if self._quick is not None:
                self._quick.audit_external("dart_lookup_failed", {"symbol": code, "error": str(exc)})
            QMessageBox.critical(self, "DART 공시 조회", str(exc))

    def _open_item_url(self, item: QTableWidgetItem) -> None:
        url = item.data(Qt.ItemDataRole.UserRole)
        if isinstance(url, str) and url:
            QDesktopServices.openUrl(QUrl(url))

    def _sym(self) -> str:
        return self._sym_edit.text().strip() or self._current_quick_symbol()

    def _open_bundle(self) -> None:
        sym = quote_plus(self._sym() or "005930")
        QDesktopServices.openUrl(
            QUrl(f"https://www.google.com/search?q=%EC%A2%85%EB%AA%A9+%EB%89%B4%EC%8A%A4+%EA%B3%B5%EC%8B%9C+{sym}")
        )
        QDesktopServices.openUrl(QUrl("https://dart.fss.or.kr/main/main.do"))

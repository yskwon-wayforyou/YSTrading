"""종목 현재가 요약 패널(증권사 연동 시세)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import gui_desktop.async_util as _async_gui
from gui_desktop.balance_summary import (
    extract_quote_display,
    extract_quote_int,
    normalize_domestic_symbol,
)
from gui_desktop.gui_settings import (
    add_watchlist_symbol,
    load_gui_settings,
    remove_watchlist_symbol,
    touch_recent_quote_symbol,
)
from gui_desktop.symbol_master import search_symbols
from gui_desktop.symbol_resolve import resolve_domestic_symbol_user_input, symbol_display_label
from kis_core.client import KisHttpClient
from kis_core.domestic.quote_rest import inquire_price_snapshot
from kis_core.errors import ProfileMismatchError

if TYPE_CHECKING:
    from gui_desktop.trading_quick_panel import TradingQuickPanel

_PRIORITY_FIELDS = ("stck_prpr", "prdy_vrss", "prdy_ctrt", "acml_vol", "stck_mxpr", "stck_llam")
_FIELD_LABELS = {
    "stck_prpr": "현재가",
    "prdy_vrss": "전일 대비",
    "prdy_ctrt": "등락률",
    "acml_vol": "누적 거래량",
    "stck_mxpr": "상한가",
    "stck_llam": "하한가",
    "stck_oprc": "시가",
    "stck_hgpr": "고가",
    "stck_lwpr": "저가",
    "hts_kor_isnm": "종목명",
    "bstp_kor_isnm": "업종",
}


class QuotePanel(QWidget):
    def __init__(self, quick: TradingQuickPanel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._quick = quick
        self._last_out_flat: dict[str, Any] = {}
        root = QVBoxLayout(self)

        splitter = QSplitter(Qt.Orientation.Horizontal, self)

        lists_col = QWidget()
        ll = QVBoxLayout(lists_col)
        ll.addWidget(QLabel("관심 종목"))
        self._lst_watch = QListWidget()
        self._lst_watch.setToolTip("더블클릭 시 조회 입력란에 반영합니다.")
        ll.addWidget(self._lst_watch, stretch=1)
        wrow = QHBoxLayout()
        self._btn_watch_add = QPushButton("관심 추가")
        self._btn_watch_add.clicked.connect(self._on_add_watch_from_input)
        wrow.addWidget(self._btn_watch_add)
        self._btn_watch_rm = QPushButton("관심 제거")
        self._btn_watch_rm.clicked.connect(self._on_remove_watch_selected)
        wrow.addWidget(self._btn_watch_rm)
        ll.addLayout(wrow)
        ll.addWidget(QLabel("최근 조회"))
        self._lst_recent = QListWidget()
        self._lst_recent.setToolTip("시세 조회 성공 시 맨 아래로 쌓입니다.")
        ll.addWidget(self._lst_recent, stretch=1)

        splitter.addWidget(lists_col)

        quote_col = QWidget()
        lay = QVBoxLayout(quote_col)
        badge = QLabel(
            "연결한 증권 계정으로 조회하는 <b>현재가·거래량</b>입니다. "
            "조회한 종목은 주문, 뉴스, 공시 화면에도 함께 사용됩니다."
        )
        badge.setWordWrap(True)
        lay.addWidget(badge)

        row = QHBoxLayout()
        row.addWidget(QLabel("종목 (코드 또는 이름)"))
        self.sym_edit = QLineEdit(quick.sym.text())
        self.sym_edit.setPlaceholderText("예: 005930, 삼성전자")
        row.addWidget(self.sym_edit)
        self.btn_symbol_search = QPushButton("종목 찾기")
        self.btn_symbol_search.clicked.connect(self.refresh_symbol_candidates)
        row.addWidget(self.btn_symbol_search)
        self.btn_quote_refresh = QPushButton("시세 조회")
        self.btn_quote_refresh.clicked.connect(self.on_refresh_quote)
        row.addWidget(self.btn_quote_refresh)
        self.btn_apply_order = QPushButton("주문에 반영")
        self.btn_apply_order.setToolTip("매매·주문 탭 종목·가격에 반영합니다.")
        self.btn_apply_order.clicked.connect(self.on_apply_to_order)
        row.addWidget(self.btn_apply_order)
        lay.addLayout(row)

        self._candidate_list = QListWidget()
        self._candidate_list.setObjectName("quoteSymbolCandidateList")
        self._candidate_list.setToolTip("후보를 더블클릭하면 조회 종목으로 선택합니다.")
        self._candidate_list.setMaximumHeight(110)
        self._candidate_list.hide()
        lay.addWidget(self._candidate_list)

        self._headline = QLabel("핵심 시세: —")
        self._headline.setWordWrap(True)
        self._headline.setTextFormat(Qt.TextFormat.RichText)
        lay.addWidget(self._headline)

        self._table = QTableWidget(0, 2)
        self._table.setHorizontalHeaderLabels(["항목", "값"])
        self._table.horizontalHeader().setStretchLastSection(True)
        lay.addWidget(self._table)

        splitter.addWidget(quote_col)
        splitter.setStretchFactor(1, 1)
        root.addWidget(splitter)

        self._lst_watch.itemDoubleClicked.connect(lambda it: self._apply_list_code_to_input(it.text()))
        self._lst_recent.itemDoubleClicked.connect(lambda it: self._apply_list_code_to_input(it.text()))
        self._candidate_list.itemDoubleClicked.connect(lambda it: self._apply_candidate_to_input(it.text()))
        self.sym_edit.textEdited.connect(lambda _t: self.refresh_symbol_candidates(show_when_empty=False))

        self._reload_symbol_lists_from_settings()

    def _reload_symbol_lists_from_settings(self) -> None:
        gs = load_gui_settings()
        self._lst_watch.clear()
        self._lst_recent.clear()
        for c in gs.hts_watchlist_codes:
            self._lst_watch.addItem(symbol_display_label(c))
        for c in gs.hts_recent_quote_codes:
            self._lst_recent.addItem(symbol_display_label(c))

    def _extract_code_from_label_row(self, label: str) -> str:
        t = label.split("(", 1)[0].strip()
        return normalize_domestic_symbol(t)

    def _apply_list_code_to_input(self, label: str) -> None:
        c = self._extract_code_from_label_row(label)
        if len(c) == 6:
            self.sym_edit.setText(c)

    def _apply_candidate_to_input(self, label: str) -> None:
        c = self._extract_code_from_label_row(label)
        if len(c) == 6:
            self.sym_edit.setText(c)
            self._candidate_list.hide()

    def refresh_symbol_candidates(self, *, show_when_empty: bool = True) -> None:
        q = self.sym_edit.text().strip()
        self._candidate_list.clear()
        if not q:
            self._candidate_list.setVisible(show_when_empty)
            return
        hits = search_symbols(q, limit=12)
        for hit in hits:
            self._candidate_list.addItem(hit.label())
        self._candidate_list.setVisible(bool(hits))

    def _on_add_watch_from_input(self) -> None:
        code, err = resolve_domestic_symbol_user_input(self.sym_edit.text())
        if err or not code:
            self.refresh_symbol_candidates()
            QMessageBox.warning(self, "종목", err or "코드를 확인하세요.")
            return
        add_watchlist_symbol(code)
        self._reload_symbol_lists_from_settings()

    def _on_remove_watch_selected(self) -> None:
        it = self._lst_watch.currentItem()
        if it is None:
            return
        c = self._extract_code_from_label_row(it.text())
        if len(c) == 6:
            remove_watchlist_symbol(c)
        self._reload_symbol_lists_from_settings()

    def on_apply_to_order(self) -> None:
        code, err = resolve_domestic_symbol_user_input(self.sym_edit.text())
        if err or not code:
            self.refresh_symbol_candidates()
            QMessageBox.warning(self, "종목", err or "코드를 확인하세요.")
            return
        px = extract_quote_int(self._last_out_flat, "stck_prpr", "STCK_PRPR")
        self._quick.sync_symbol_and_price_hint(code, px)
        QMessageBox.information(self, "주문 반영", f"종목 {code}" + (f", 가격 {px}" if px else ""))

    def on_refresh_quote(self) -> None:
        code, err = resolve_domestic_symbol_user_input(self.sym_edit.text())
        if err or not code:
            self.refresh_symbol_candidates()
            QMessageBox.warning(self, "종목", err or "코드를 확인하세요.")
            return
        self.sym_edit.setText(code)
        self._candidate_list.hide()
        sym = normalize_domestic_symbol(code)
        if len(sym) < 6:
            QMessageBox.warning(self, "종목코드", "여섯 자리 종목 코드로 정규화할 수 없습니다.")
            return
        try:
            prof = self._quick.build_kis_profile()
            prof.validate_host_alignment(relaxed=False)

            async def doit() -> dict:
                async with KisHttpClient(prof) as cli:
                    return await inquire_price_snapshot(cli, symbol=sym)

            out = _async_gui.run_blocking(doit())
            self._quick.audit_external("quote_rest_ok", {"symbol": sym, "preview": str(out)[:1500]})
            touch_recent_quote_symbol(sym)
            self._reload_symbol_lists_from_settings()
            out_flat = self._flatten_output(out)
            self._last_out_flat = dict(out_flat)
            self._fill_headline(out_flat)
            self._fill_table(out_flat)
            px = extract_quote_int(out_flat, "stck_prpr", "STCK_PRPR")
            port = self._quick.quote_port
            if port is not None and px is not None:
                port.put_rest_snapshot(sym, float(px))
                self._quick.refresh_tier_footer(sym)
            self._quick.sync_symbol_and_price_hint(sym, px)
            QMessageBox.information(
                self,
                "시세",
                "조회했습니다. 같은 종목이 주문·뉴스·공시 화면에도 반영됩니다.",
            )
        except ProfileMismatchError as exc:
            QMessageBox.critical(self, "프로필", str(exc))
        except Exception as exc:
            self._quick.audit_external("quote_rest_failed", {"symbol": sym, "error": str(exc)})
            QMessageBox.critical(self, "시세", str(exc))

    @staticmethod
    def _flatten_output(out: dict) -> dict[str, Any]:
        o = out.get("output") if isinstance(out.get("output"), dict) else out
        return dict(o) if isinstance(o, dict) else {}

    def _fill_headline(self, out_flat: dict[str, Any]) -> None:
        prpr = extract_quote_int(out_flat, "stck_prpr", "STCK_PRPR")
        vrss = extract_quote_display(out_flat, "prdy_vrss", "PRDY_VRSS")
        ctr = extract_quote_display(out_flat, "prdy_ctrt", "PRDY_CTRT")
        vol = extract_quote_display(out_flat, "acml_vol", "ACML_VOL")
        parts = []
        if prpr is not None:
            parts.append(f"현재가 <b>{prpr:,}</b>")
        parts.append(f"전일대비 {vrss}")
        parts.append(f"등락률 {ctr}")
        parts.append(f"거래량 {vol}")
        self._headline.setText(" · ".join(str(p) for p in parts))

    def _fill_table(self, out_flat: dict[str, Any]) -> None:
        items = sorted(out_flat.items(), key=lambda x: str(x[0]))
        priority = [kv for kv in items if kv[0].lower() in {k.lower() for k in _PRIORITY_FIELDS}]
        rest = [kv for kv in items if kv[0].lower() not in {k.lower() for k in _PRIORITY_FIELDS}]
        merged = priority + rest
        self._table.setRowCount(0)
        for k, v in merged[:40]:
            self._append_row(str(k), str(v))

    def _append_row(self, k: str, v: str) -> None:
        r = self._table.rowCount()
        self._table.insertRow(r)
        label = _FIELD_LABELS.get(k.lower(), k)
        self._table.setItem(r, 0, QTableWidgetItem(label))
        it = QTableWidgetItem(v)
        it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self._table.setItem(r, 1, it)

"""현황(SCR-HOME): KPI·보유표 + 통합잔고 조회 동선. doc/28–29."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QTimer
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

from gui_desktop.balance_summary import summarize_balance_for_ui
from gui_desktop.gui_settings import persist_account_fields
from gui_desktop.markets_snapshot import fetch_frankfurter_usd_krw, fetch_naver_kospi_kosdaq_indices


class HtsDashboardPanel(QWidget):
    def __init__(self, quick: QWidget, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._quick = quick
        lay = QVBoxLayout(self)

        banner = QLabel(
            "<b>현황</b> — 모의·실전 구분은 <b>매매·주문</b> 탭과 같습니다. "
            "「통합잔고 조회」를 실행하면 아래 숫자와 보유 목록이 갱신됩니다."
        )
        banner.setWordWrap(True)
        lay.addWidget(banner)

        self._market_strip = QLabel("지수·환율: 불러오는 중…")
        self._market_strip.setWordWrap(True)
        lay.addWidget(self._market_strip)

        acc = QHBoxLayout()
        acc.addWidget(QLabel("계좌번호(8자리)"))
        self._cano = QLineEdit()
        self._cano.setPlaceholderText("예: 12345678")
        acc.addWidget(self._cano)
        acc.addWidget(QLabel("상품코드(2)"))
        self._prdt = QLineEdit("01")
        self._prdt.setPlaceholderText("예: 01")
        acc.addWidget(self._prdt)
        btn_apply = QPushButton("저장·반영")
        btn_apply.setToolTip("현황 탭에서 입력한 계좌 정보를 저장하고, 매매·주문 화면과 동기화합니다.")
        btn_apply.clicked.connect(self._apply_account_to_quick)
        acc.addWidget(btn_apply)
        acc.addStretch(1)
        lay.addLayout(acc)

        kpi_row = QHBoxLayout()
        self._kpi_val_cash, _ = self._add_kpi_box(kpi_row, "예수금(추정)")
        self._kpi_val_tot, _ = self._add_kpi_box(kpi_row, "총평가(추정)")
        self._kpi_val_pnl, _ = self._add_kpi_box(kpi_row, "추정손익(추정)")
        lay.addLayout(kpi_row)

        empty = QLabel("통합잔고 조회를 실행하면 여기에 보유 종목이 반영됩니다.")
        empty.setObjectName("htsDashboardHint")
        empty.setWordWrap(True)
        lay.addWidget(empty)
        self._empty_hint = empty

        cols = ["종목코드", "종목명", "보유수량", "평균매입", "현재가", "평가금액"]
        self._table = QTableWidget(0, len(cols))
        self._table.setHorizontalHeaderLabels(cols)
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        lay.addWidget(self._table, stretch=1)

        self.btn_balance = QPushButton("잔고 조회 실행 (통합잔고)")
        self.btn_balance.clicked.connect(self._on_balance)
        lay.addWidget(self.btn_balance)

        self._market_timer = QTimer(self)
        self._market_timer.setInterval(60_000)
        self._market_timer.timeout.connect(self._refresh_market_strip)
        QTimer.singleShot(0, self._refresh_market_strip)
        self._market_timer.start()
        QTimer.singleShot(0, self._sync_account_from_quick)

    @staticmethod
    def _add_kpi_box(row: QHBoxLayout, title: str) -> tuple[QLabel, QWidget]:
        box = QWidget()
        vl = QVBoxLayout(box)
        vl.addWidget(QLabel(f"<small>{title}</small>"))
        val = QLabel("—")
        val.setStyleSheet("font-weight:600;font-size:15px")
        vl.addWidget(val)
        row.addWidget(box)
        return val, box

    def _refresh_market_strip(self) -> None:
        try:
            idx = fetch_naver_kospi_kosdaq_indices(timeout=6.0)
            usd = fetch_frankfurter_usd_krw(timeout=6.0)
        except Exception:
            self._market_strip.setText(
                "지수·환율: 일시 조회 실패(네트워크). 잠시 후 자동으로 재시도합니다.",
            )
            return
        parts: list[str] = []
        if "KOSPI" in idx:
            parts.append(f"KOSPI {idx['KOSPI']:,.2f}")
        if "KOSDAQ" in idx:
            parts.append(f"KOSDAQ {idx['KOSDAQ']:,.2f}")
        if usd is not None:
            parts.append(f"USD/KRW {usd:,.2f}")
        self._market_strip.setText(
            "지수·환율 · " + " · ".join(parts) if parts else "지수·환율: 응답에 데이터가 없습니다.",
        )

    def apply_balance_snapshot(self, api: dict[str, Any] | None) -> None:
        if not api:
            return
        kpis, holdings = summarize_balance_for_ui(api)
        self._kpi_val_cash.setText(kpis.get("예수금(추정)", "—"))
        self._kpi_val_tot.setText(kpis.get("총평가(추정)", "—"))
        self._kpi_val_pnl.setText(kpis.get("추정손익(추정)", "—"))
        self._table.setRowCount(0)
        for row in holdings:
            r = self._table.rowCount()
            self._table.insertRow(r)
            vals = [
                row.get("종목코드", "—"),
                row.get("종목명", "—"),
                row.get("보유수량", "—"),
                row.get("평균매입", "—"),
                row.get("현재가", "—"),
                row.get("평가금액", "—"),
            ]
            for c, txt in enumerate(vals):
                item = QTableWidgetItem(txt)
                self._table.setItem(r, c, item)
        self._empty_hint.setVisible(len(holdings) == 0)

    def _on_balance(self) -> None:
        self._apply_account_to_quick()
        fn = getattr(self._quick, "on_balance", None)
        if callable(fn):
            fn()

    def _sync_account_from_quick(self) -> None:
        q = self._quick
        try:
            cano = getattr(getattr(q, "cano", None), "text", lambda: "")().strip()
            prdt = getattr(getattr(q, "acnt_prdt", None), "text", lambda: "")().strip()
        except Exception:
            return
        if cano and not self._cano.text().strip():
            self._cano.setText(cano)
        if prdt and (not self._prdt.text().strip() or self._prdt.text().strip() == "01"):
            self._prdt.setText(prdt)

    def _apply_account_to_quick(self) -> None:
        cano = self._cano.text().strip()
        prdt = self._prdt.text().strip() or "01"
        if len(cano) != 8 or not cano.isdigit():
            QMessageBox.warning(self, "계좌번호", "8자리 숫자 계좌번호를 입력하세요.")
            self._cano.setFocus()
            return
        if len(prdt) != 2 or not prdt.isdigit():
            QMessageBox.warning(self, "상품코드", "2자리 상품코드를 입력하세요.")
            self._prdt.setFocus()
            return
        persist_account_fields(cano=cano, acnt_prdt_cd=prdt)
        q = self._quick
        try:
            getattr(q, "cano").setText(cano)
            getattr(q, "acnt_prdt").setText(prdt)
        except Exception:
            return

"""Tier_C: 로컬 `seed_closes.json`(ML 데모) 기반 간이 시계열 차트."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any

from PySide6.QtCore import QPointF, Qt
from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from gui_desktop.gui_settings import load_gui_settings

if TYPE_CHECKING:
    from gui_desktop.trading_quick_panel import TradingQuickPanel


def _load_closes(artifact_root: Path) -> list[float] | None:
    p = artifact_root / "seed_closes.json"
    if not p.is_file():
        return None
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None
    if not isinstance(raw, list):
        return None
    try:
        return [float(x) for x in raw]
    except (TypeError, ValueError):
        return None


def _ma(values: list[float], period: int) -> list[float | None]:
    out: list[float | None] = []
    for i in range(len(values)):
        if i + 1 < period:
            out.append(None)
        else:
            window = values[i + 1 - period : i + 1]
            out.append(sum(window) / period)
    return out


class ChartPanel(QWidget):
    def __init__(self, quick: TradingQuickPanel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._quick = quick
        self._lazy_initialized = False
        outer = QVBoxLayout(self)

        lbl = QLabel(
            "데이터 소스 배지: Tier_C (로컬 seed_closes.json) — 증시 실시간과 불일치할 수 있음",
        )
        lbl.setWordWrap(True)
        outer.addWidget(lbl)

        ctr = QHBoxLayout()
        _per = load_gui_settings().hts_chart_ma_period
        self.cb_ma = QCheckBox(f"단순 MA (기본 {_per}) 표시")
        self.cb_ma.setChecked(load_gui_settings().hts_chart_show_ma)
        self.cb_ma.stateChanged.connect(self._lazy_refresh_after_init)
        ctr.addWidget(self.cb_ma)
        ctr.addStretch(1)
        outer.addLayout(ctr)

        self._chart_host = QWidget()
        self._chart_layout = QVBoxLayout(self._chart_host)
        outer.addWidget(self._chart_host, stretch=1)

        quick.artifact_dir.textChanged.connect(lambda _t: self._lazy_refresh_after_init())
        self._chart_layout.addWidget(
            QLabel("차트는「차트」탭 선택 시 초기화됩니다 (QtCharts·헤드리스 충돌 방지)."),
        )

    def lazy_init_when_shown_first_time(self) -> None:
        if self._lazy_initialized:
            return
        self._lazy_initialized = True
        self._try_qcharts_import()
        while self._chart_layout.count():
            it = self._chart_layout.takeAt(0)
            w = it.widget()
            if w is not None:
                w.deleteLater()
        self._refresh_chart()

    def _lazy_refresh_after_init(self) -> None:
        if self._lazy_initialized:
            self._refresh_chart()

    def _hts_chart_ma_period(self) -> int:
        gs = getattr(self._quick, "_gui_settings", None)
        return gs.hts_chart_ma_period if gs is not None else 20

    def _try_qcharts_import(self) -> None:
        self._QTCH: Any = None
        if os.environ.get("AST_GUI_ALLOW_QCHARTS", "").strip().lower() not in ("1", "true", "yes", "on"):
            return
        try:
            from PySide6 import QtCharts  # noqa: PLC0415

            self._QTCH = QtCharts
        except Exception:
            self._QTCH = None

    def _clear_host(self) -> None:
        while self._chart_layout.count():
            it = self._chart_layout.takeAt(0)
            w = it.widget()
            if w is not None:
                w.deleteLater()

    def _refresh_chart(self) -> None:
        self._clear_host()
        root = Path(self._quick.artifact_dir.text().strip() or "").expanduser()
        closes = _load_closes(root)
        if not closes:
            self._chart_layout.addWidget(
                QLabel("seed_closes.json 이 없습니다. ML 데모 학습 또는 직접 JSON 배열(double) 저장."),
            )
            return

        if self._QTCH is None:
            tail = closes[-120:]
            lo, hi = min(tail), max(tail)
            span = max(hi - lo, 1e-9)
            bar = "".join(["▁▂▃▄▅▆▇█"[min(7, int((x - lo) / span * 7))] for x in tail])
            self._chart_layout.addWidget(QLabel("QtCharts 미탑재 또는 import 실패 — ASCII 스파크라인"))
            self._chart_layout.addWidget(QLabel(bar))
            if self.cb_ma.isChecked():
                ma = _ma(closes, self._hts_chart_ma_period())
                ma_tail = [x for x in ma[-120:] if x is not None]
                if ma_tail:
                    lo2, hi2 = min(ma_tail), max(ma_tail)
                    span2 = max(hi2 - lo2, 1e-9)
                    bar2 = "".join(
                        ["▁▂▃▄▅▆▇█"[min(7, int((x - lo2) / span2 * 7))] for x in ma_tail],
                    )
                    self._chart_layout.addWidget(QLabel("MA"))
                    self._chart_layout.addWidget(QLabel(bar2))
            return

        QtCharts = self._QTCH
        series_price = QtCharts.QLineSeries()
        series_price.setName("종가(seed)")
        for i, v in enumerate(closes[-520:]):
            series_price.append(QPointF(float(i), v))

        chart = QtCharts.QChart()
        chart.addSeries(series_price)
        chart.legend().show()
        axis_x = QtCharts.QValueAxis()
        axis_y = QtCharts.QValueAxis()
        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series_price.attachAxis(axis_x)
        series_price.attachAxis(axis_y)

        tail = closes[-520:]
        axis_x.setRange(0, float(max(len(tail) - 1, 0)))
        ymin, ymax = min(tail), max(tail)
        pad = max((ymax - ymin) * 0.05, 1.0)
        axis_y.setRange(ymin - pad, ymax + pad)

        if self.cb_ma.isChecked():
            mas = _ma(closes, self._hts_chart_ma_period())
            s_ma = QtCharts.QLineSeries()
            s_ma.setName(f"MA{self._hts_chart_ma_period()}")
            start = len(closes) - len(tail)
            for i, v in enumerate(mas[start:]):
                if v is None:
                    continue
                s_ma.append(QPointF(float(i), float(v)))
            chart.addSeries(s_ma)
            s_ma.attachAxis(axis_x)
            s_ma.attachAxis(axis_y)

        view = QtCharts.QChartView(chart)
        self._chart_layout.addWidget(view)

"""추세 시각화: (1) 연동 종목 + seed_closes Tier_C · (2) 코스피/코스닥 지수 스냅샷 누적선."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any

from PySide6.QtCore import QPointF, Qt
from PySide6.QtWidgets import QCheckBox, QComboBox, QHBoxLayout, QLabel, QVBoxLayout, QWidget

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


def _chunk_means(values: list[float], chunk: int) -> list[float]:
    if chunk <= 1 or not values:
        return values
    out: list[float] = []
    for i in range(0, len(values), chunk):
        window = values[i : i + chunk]
        out.append(sum(window) / len(window))
    return out


def _minute_sim_interp(segment: list[float]) -> list[float]:
    if len(segment) < 2:
        return segment
    out: list[float] = []
    steps = 12
    for i in range(len(segment) - 1):
        a, b = segment[i], segment[i + 1]
        for s in range(steps):
            t = s / steps
            out.append(a * (1 - t) + b * t)
    out.append(segment[-1])
    return out[-2000:] if len(out) > 2000 else out


def _series_for_ui_timeframe(full: list[float], label: str, *, kind: str) -> tuple[list[float], str]:
    """kind: ``stock`` | ``index`` — 범례 접미 문구 구분."""

    if kind == "index":
        suffix = "(공개 지수 요약)"
    else:
        suffix = "(참고용 종가)"
    if label.startswith("일"):
        tail = full[-780:]
        return tail, suffix
    if label.startswith("주"):
        base = full[-3640:] if len(full) > 3640 else full
        agg = _chunk_means(base, 5)[-780:]
        return agg, suffix + " → 5구간 평균"
    if label.startswith("월"):
        base = full[-6000:] if len(full) > 6000 else full
        agg = _chunk_means(base, 21)[-360:]
        return agg, suffix + " → 21구간 평균"
    if label.startswith("분"):
        seg = full[-480:] if len(full) > 480 else full
        return _minute_sim_interp(seg), suffix + " → 분 단위 시뮬(선형)"
    return full[-520:], suffix


def _ma(values: list[float], period: int) -> list[float | None]:
    out: list[float | None] = []
    for i in range(len(values)):
        if i + 1 < period:
            out.append(None)
        else:
            window = values[i + 1 - period : i + 1]
            out.append(sum(window) / period)
    return out


def _refresh_index_samples(code: str) -> list[float]:
    from gui_desktop.market_index_history import get_index_series, record_index_snapshot
    from gui_desktop.markets_snapshot import fetch_naver_kospi_kosdaq_indices

    try:
        snap = fetch_naver_kospi_kosdaq_indices()
        record_index_snapshot(snap)
    except Exception:
        pass
    raw = get_index_series(code)
    if len(raw) >= 2:
        return raw
    if len(raw) == 1:
        return [raw[0], raw[0]]
    return []


class ChartPanel(QWidget):
    def __init__(self, quick: TradingQuickPanel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._quick = quick
        self._lazy_initialized = False
        outer = QVBoxLayout(self)

        self._sym_link_lbl = QLabel()
        self._sym_link_lbl.setWordWrap(True)
        self._update_sym_link_text()
        quick.sym.textChanged.connect(lambda _t: self._update_sym_link_text())
        outer.addWidget(self._sym_link_lbl)

        tgt = QHBoxLayout()
        tgt.addWidget(QLabel("차트 대상"))
        self.cb_chart_target = QComboBox()
        self.cb_chart_target.addItems(
            [
                "선택 종목 — 연습·참고용 추세",
                "코스피 지수 — 공개 요약",
                "코스닥 지수 — 공개 요약",
            ],
        )
        self.cb_chart_target.setToolTip(
            "종목은 매매 탭에서 고른 종목과 맞춥니다. 지수는 공개 웹 정보를 간격마다 받아 만든 참고선입니다.",
        )
        self.cb_chart_target.currentIndexChanged.connect(lambda _i: self._lazy_refresh_after_init())
        tgt.addWidget(self.cb_chart_target)
        tgt.addStretch(1)
        outer.addLayout(tgt)

        self._tier_badge = QLabel(
            "<small>"
            "종목 곡선은 학습·참고용 예시 데이터, 지수 곡선은 공개 요약 정보입니다. "
            "실시간 매매판단 전용 차트가 아닙니다."
            "</small>",
        )
        self._tier_badge.setWordWrap(True)
        outer.addWidget(self._tier_badge)

        tf_row = QHBoxLayout()
        tf_row.addWidget(QLabel("차트 구간"))
        self.cb_tf = QComboBox()
        self.cb_tf.addItems(["일", "주", "월", "분(참고)", "초(준비 중)"])
        m = self.cb_tf.model()
        it = m.item(self.cb_tf.count() - 1)
        if it is not None:
            it.setEnabled(False)
        self.cb_tf.setToolTip("‘초’ 단위 실시간 봉은 아직 제공하지 않습니다.")
        self.cb_tf.currentIndexChanged.connect(lambda _idx: self._lazy_refresh_after_init())
        tf_row.addWidget(self.cb_tf)
        tf_row.addStretch(1)
        outer.addLayout(tf_row)

        ctr = QHBoxLayout()
        _per = load_gui_settings().hts_chart_ma_period
        self.cb_ma = QCheckBox(f"단순 이동평균 (기본 {_per})")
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
            QLabel(
                "이 영역은 위쪽 종목 시세와 함께 쓰이며,\n「종목 조회」 화면으로 처음 올 때 그려집니다.",
            ),
        )

    def _update_sym_link_text(self) -> None:
        s = self._quick.sym.text().strip()
        self._sym_link_lbl.setText(
            "매매·주문 탭과 맞추는 <b>종목</b>: "
            + (f"<b>{s}</b>" if s else "— (<i>먼저 매매 탭에서 종목을 정하세요.</i>)"),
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
        idx = self.cb_chart_target.currentIndex()
        tf_label = self.cb_tf.currentText()

        if idx == 0:
            root = Path(self._quick.artifact_dir.text().strip() or "").expanduser()
            closes = _load_closes(root)
            if not closes:
                self._chart_layout.addWidget(
                    QLabel(
                        "<b>종목 추세를 그릴 참고 데이터가 없습니다.</b><br/>"
                        "「전략/자동매매 준비」 탭에서 예시 학습을 한 번 실행하거나, "
                        "아래 차트 대상에서 <b>코스피·코스닥</b>을 고르세요.",
                    ),
                )
                return
            kind = "stock"
            agg, suf = _series_for_ui_timeframe(closes, tf_label, kind=kind)
            caption = QLabel(
                f"<b>종목 {self._quick.sym.text().strip() or '?'} 추세</b> — 구간 <b>{tf_label}</b> {suf}",
            )
            legend = f"참고({tf_label})"
        elif idx == 1:
            kind = "index"
            pts = _refresh_index_samples("KOSPI")
            if len(pts) < 2:
                self._chart_layout.addWidget(
                    QLabel(
                        "<b>코스피 곡선을 만들 데이터가 부족합니다.</b><br/>"
                        "네트워크 연결 확인 후 차트 새로 고침(탭 재입장) 또는 잠시 뒤 다시 조회해 보세요.",
                    ),
                )
                return
            agg, suf = _series_for_ui_timeframe(pts, tf_label, kind=kind)
            caption = QLabel(f"<b>코스피</b> — 구간 <b>{tf_label}</b> {suf}")
            legend = "KOSPI"
        else:
            kind = "index"
            pts = _refresh_index_samples("KOSDAQ")
            if len(pts) < 2:
                self._chart_layout.addWidget(
                    QLabel(
                        "<b>코스닥 곡선을 만들 데이터가 부족합니다.</b><br/>네트워크·방화벽 확인 후 재시도하세요.",
                    ),
                )
                return
            agg, suf = _series_for_ui_timeframe(pts, tf_label, kind=kind)
            caption = QLabel(f"<b>코스닥</b> — 구간 <b>{tf_label}</b> {suf}")
            legend = "KOSDAQ"

        caption.setWordWrap(True)
        self._chart_layout.addWidget(caption)

        tail = agg[-520:] if len(agg) > 520 else agg
        self._paint_series(tail, agg, legend, tf_label)

    def _paint_series(self, tail: list[float], agg_full: list[float], legend_short: str, tf_label: str) -> None:
        if self._QTCH is None:
            viz = agg_full[-160:] if len(agg_full) > 160 else agg_full
            if len(viz) < 2:
                self._chart_layout.addWidget(QLabel("표시할 점이 너무 적습니다."))
                return
            lo, hi = min(viz), max(viz)
            span = max(hi - lo, 1e-9)
            bar = "".join(["▁▂▃▄▅▆▇█"[min(7, int((x - lo) / span * 7))] for x in viz])
            self._chart_layout.addWidget(QLabel("간단 문자로 본 추세 (고급 차트는 환경 옵션에서 켤 수 있음)"))
            self._chart_layout.addWidget(QLabel(bar))
            if self.cb_ma.isChecked():
                ma = _ma(agg_full, self._hts_chart_ma_period())
                ma_tail_raw = ma[-160:] if len(ma) > 160 else ma
                ma_tail = [x for x in ma_tail_raw if x is not None]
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
        series_price.setName(f"{legend_short} ({tf_label})")
        for i, v in enumerate(tail):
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

        axis_x.setRange(0, float(max(len(tail) - 1, 0)))
        ymin, ymax = min(tail), max(tail)
        pad = max((ymax - ymin) * 0.05, 1e-3)
        axis_y.setRange(ymin - pad, ymax + pad)

        if self.cb_ma.isChecked():
            mas = _ma(agg_full, self._hts_chart_ma_period())
            s_ma = QtCharts.QLineSeries()
            s_ma.setName(f"MA{self._hts_chart_ma_period()}")
            start = len(agg_full) - len(tail)
            for i, v in enumerate(mas[start:]):
                if v is None:
                    continue
                s_ma.append(QPointF(float(i), float(v)))
            chart.addSeries(s_ma)
            s_ma.attachAxis(axis_x)
            s_ma.attachAxis(axis_y)

        view = QtCharts.QChartView(chart)
        self._chart_layout.addWidget(view)

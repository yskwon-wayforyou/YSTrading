"""자동 매매·ML 아티팩트 — 매매 탭과 역할 분리(cycle III)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from gui_desktop.approval_queue_widget import ApprovalQueueWidget

if TYPE_CHECKING:
    from gui_desktop.trading_quick_panel import TradingQuickPanel


class MLModelPanel(QWidget):
    def __init__(self, quick: TradingQuickPanel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._quick = quick
        lay = QVBoxLayout(self)
        banner = QLabel(
            "<b>전략/자동매매 준비</b> — 예측 기능이 쓰는 폴더와 연습용 학습은 여기에서 합니다. "
            "실제 주문과 계좌 연결은 <b>매매·주문</b> 탭 또는 <b>설정…</b>에서 다룹니다."
        )
        banner.setWordWrap(True)
        lay.addWidget(banner)

        ar = QHBoxLayout()
        ar.addWidget(QLabel("모델 저장 폴더"))
        ar.addWidget(quick.artifact_dir, stretch=1)
        lay.addLayout(ar)

        row = QHBoxLayout()
        row.addWidget(quick.btn_art_apply)
        lay.addLayout(row)

        ml_row = QHBoxLayout()
        ml_row.addWidget(quick.btn_train_demo)
        ml_row.addWidget(quick.btn_model_hint)
        ml_row.addWidget(quick.btn_export_events)
        lay.addLayout(ml_row)

        hint = QLabel(
            "위에서 적은 폴더가 예측 기능에 사용됩니다. "
            "폴더를 바꾼 뒤에는 「폴더 반영 후 예측·연동 다시 불러오기」를 누르세요.",
        )
        hint.setWordWrap(True)
        lay.addWidget(hint)

        self._approval_queue = ApprovalQueueWidget(quick, self)
        lay.addWidget(self._approval_queue)

        lay.addStretch(1)

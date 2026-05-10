"""HTS 형태 레이아웃·표시 옵션 (자격 증명은 기존「설정…」)."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QSpinBox,
    QVBoxLayout,
)

from gui_desktop.gui_settings import load_gui_settings, save_gui_settings


class HtsEnvironmentDialog(QDialog):
    def __init__(
        self,
        parent,
        *,
        on_saved: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("HTS 환경…")
        self._on_saved = on_saved
        gs = load_gui_settings()

        root = QVBoxLayout(self)
        root.addWidget(
            QLabel(
                "자격 증명·볼트·시작 프로필은 메뉴「환경 → 설정…」에서 편집합니다.\n"
                "여기서는 창 구성·차트 기본 옵션만 저장합니다.",
            ),
        )

        g1 = QGroupBox("창")
        f1 = QFormLayout(g1)
        self.cb_tabs = QCheckBox("탭형 HTS 셸 사용 (끄면 빠른 매매 단일 화면)")
        self.cb_tabs.setChecked(gs.hts_use_tabbed_shell)
        f1.addRow(self.cb_tabs)
        root.addWidget(g1)

        g2 = QGroupBox("차트 (Tier_C 기본)")
        f2 = QFormLayout(g2)
        self.cb_ma_default = QCheckBox("기동 시 MA 표시")
        self.cb_ma_default.setChecked(gs.hts_chart_show_ma)
        self.sp_ma = QSpinBox()
        self.sp_ma.setRange(2, 240)
        self.sp_ma.setValue(gs.hts_chart_ma_period)
        f2.addRow(self.cb_ma_default)
        f2.addRow("MA 기간", self.sp_ma)
        root.addWidget(g2)

        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(self._apply)
        box.rejected.connect(self.reject)
        root.addWidget(box)

    def _apply(self) -> None:
        gs = load_gui_settings()
        gs.schema = max(gs.schema, 3)
        gs.hts_use_tabbed_shell = self.cb_tabs.isChecked()
        gs.hts_chart_show_ma = self.cb_ma_default.isChecked()
        gs.hts_chart_ma_period = int(self.sp_ma.value())
        gs.hts_ws_show_env_banner = True
        save_gui_settings(gs)
        if self._on_saved is not None:
            self._on_saved()
        self.accept()

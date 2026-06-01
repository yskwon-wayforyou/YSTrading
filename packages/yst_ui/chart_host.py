"""Chart host wrapper — SCR-HOME / UC-003 (delegates to existing ChartPanel when embedded)."""

from __future__ import annotations

from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class ChartHost(QWidget):
    """Placeholder host; gui_desktop.ChartPanel is attached by MainShell."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        lay = QVBoxLayout(self)
        self._hint = QLabel("차트 영역 — 종목 선택 후 표시됩니다.", self)
        self._hint.setWordWrap(True)
        lay.addWidget(self._hint)
        self._embedded: QWidget | None = None

    def embed(self, widget: QWidget) -> None:
        if self._embedded is not None:
            self._embedded.setParent(None)
        self._hint.hide()
        lay = self.layout()
        assert lay is not None
        lay.addWidget(widget)
        self._embedded = widget

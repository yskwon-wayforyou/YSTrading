"""Data tier footer banner — P2-05, UI-004 plain language."""

from __future__ import annotations

from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget


def tier_label(tier: str) -> str:
    """User-facing tier label (no internal 'Tier' jargon in primary text)."""
    mapping = {
        "A": "실시간 시세",
        "B": "준실시간 시세",
        "C": "지연·REST 시세",
        "0": "일봉 데이터",
        "1": "분봉 데이터",
    }
    return mapping.get(tier.upper(), "시세 출처 확인 중")


class TierFooter(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("tierFooter")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 4, 8, 4)
        self._primary = QLabel("", self)
        self._secondary = QLabel("", self)
        self._secondary.setStyleSheet("color: #6b7280; font-size: 11px;")
        lay.addWidget(self._primary)
        lay.addWidget(self._secondary)

    def set_tier(self, tier: str, *, detail: str = "") -> None:
        self._primary.setText(tier_label(tier))
        self._secondary.setText(detail)

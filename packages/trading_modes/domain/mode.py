"""Trading mode identifiers — INT-001 §2.6."""

from __future__ import annotations

from enum import Enum


class TradingMode(str, Enum):
    MANUAL = "MANUAL"
    DAY = "DAY"
    LONG = "LONG"
    AI = "AI"

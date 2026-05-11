from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum

from kis_core.errors import ValidationError


class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"


@dataclass
class StockOrderIntent:
    """Normalized domestic cash order intent (minimal fields — extend per KIS docs)."""

    symbol: str
    quantity: int
    limit_price: int
    client_order_id: str | None = None

    def __post_init__(self) -> None:
        s = self.symbol.strip()
        if not re.fullmatch(r"[0-9]{6,12}", s):
            raise ValidationError("symbol must be 6–12 digits (domestic code)")
        self.symbol = s
        if self.quantity <= 0:
            raise ValidationError("quantity must be > 0")
        if self.limit_price <= 0:
            raise ValidationError("limit_price must be > 0")
        if self.client_order_id is not None and len(self.client_order_id) > 64:
            raise ValidationError("client_order_id too long (max 64)")

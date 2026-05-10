from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"


class StockOrderIntent(BaseModel):
    """Normalized domestic cash order intent (minimal fields — extend per KIS docs)."""

    symbol: str = Field(min_length=6, max_length=12, pattern=r"^[0-9]+$")
    quantity: int = Field(gt=0)
    limit_price: int = Field(gt=0, description="KRW integer price hook / limit")
    client_order_id: str | None = Field(default=None, max_length=64)

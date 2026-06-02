"""QuotePort adapter — MarketSnapshotCache + KisRealtimeHub (P1-03, P2-05)."""

from __future__ import annotations

from datetime import datetime, timezone

from kis_core.market_cache import MarketSnapshotCache
from kis_core.ws_optional import KisRealtimeHub
from trading_modes.domain.dtos import MarketSnapshotDTO


class QuoteUnavailableError(LookupError):
    def __init__(self, symbol: str) -> None:
        super().__init__(f"no cached quote for {symbol}")
        self.symbol = symbol


class KisQuotePort:
    """Caches REST/WS snapshots and exposes tier metadata for the UI footer."""

    def __init__(
        self,
        *,
        hub: KisRealtimeHub,
        cache: MarketSnapshotCache[MarketSnapshotDTO] | None = None,
        stale_after_sec: float = 5.0,
    ) -> None:
        self._hub = hub
        self._cache = cache or MarketSnapshotCache(stale_after_sec=stale_after_sec)
        self._last_symbol = ""

    @property
    def last_symbol(self) -> str:
        return self._last_symbol

    @property
    def hub(self) -> KisRealtimeHub:
        return self._hub

    def _resolve_tier(self, *, source: str) -> str:
        if self._hub.fallback_active or source == "REST" and self._hub.requested_via_env:
            if self._hub.fallback_active:
                return "C"
            return "B" if source == "WS" else "A"
        if source == "WS" and self._hub.requested_via_env:
            return "B"
        return "A"

    def put_rest_snapshot(self, symbol: str, last_price: float) -> MarketSnapshotDTO:
        now = datetime.now(timezone.utc)
        dto = MarketSnapshotDTO(
            symbol=symbol,
            last_price=last_price,
            as_of=now,
            tier=self._resolve_tier(source="REST"),
            source="REST",
        )
        self._cache.put(symbol, dto)
        self._last_symbol = symbol
        if self._hub.requested_via_env:
            self._hub.record_tick()
        return dto

    def record_ws_tick(self, symbol: str, last_price: float) -> MarketSnapshotDTO:
        now = datetime.now(timezone.utc)
        dto = MarketSnapshotDTO(
            symbol=symbol,
            last_price=last_price,
            as_of=now,
            tier=self._resolve_tier(source="WS"),
            source="WS",
        )
        self._cache.put(symbol, dto)
        self._last_symbol = symbol
        self._hub.record_tick()
        return dto

    def get_snapshot(self, symbol: str) -> MarketSnapshotDTO:
        snap = self._cache.get(symbol)
        if snap is None:
            raise QuoteUnavailableError(symbol)
        return snap

    def age_sec(self, symbol: str) -> float | None:
        return self._cache.age_sec(symbol)

    def is_stale(self, symbol: str) -> bool:
        return self._cache.is_stale(symbol)

    def current_tier(self, symbol: str | None = None) -> str:
        sym = symbol or self._last_symbol
        if sym:
            cached = self._cache.get(sym)
            if cached is not None:
                if self._hub.fallback_active:
                    return "C"
                if self._cache.is_stale(sym):
                    return "C"
                return cached.tier
        if self._hub.fallback_active:
            return "C"
        if self._hub.requested_via_env:
            return "B"
        return "A"

    def footer_detail(self, symbol: str | None = None) -> str:
        sym = symbol or self._last_symbol
        parts = [self._hub.status_line()]
        if sym:
            age = self._cache.age_sec(sym)
            if age is not None:
                parts.append(f"마지막 시세 {age:.1f}s 전")
            if self._cache.is_stale(sym):
                parts.append("시세 갱신 필요")
        return " · ".join(parts)

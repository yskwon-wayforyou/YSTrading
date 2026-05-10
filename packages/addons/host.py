from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable


@dataclass
class AddonContext:
    profile_kind: str
    extra: dict[str, Any]


@runtime_checkable
class TradingAddon(Protocol):
    name: str

    async def on_startup(self, ctx: AddonContext) -> None: ...

    async def on_shutdown(self) -> None: ...

    async def propose_action(self, ctx: AddonContext, snapshot: dict[str, Any]) -> dict[str, Any] | None:
        """Return optional suggestion payload; executor must validate."""


class NoOpAddon:
    name = "noop"

    async def on_startup(self, ctx: AddonContext) -> None:
        _ = ctx

    async def on_shutdown(self) -> None:
        return

    async def propose_action(self, ctx: AddonContext, snapshot: dict[str, Any]) -> dict[str, Any] | None:
        _ = (ctx, snapshot)
        return None


class AddonHost:
    """Loads addons (stub: single noop)."""

    def __init__(self) -> None:
        self.addons: list[TradingAddon] = [NoOpAddon()]

    async def startup(self, ctx: AddonContext) -> None:
        for a in self.addons:
            await a.on_startup(ctx)

    async def shutdown(self) -> None:
        for a in self.addons:
            await a.on_shutdown()

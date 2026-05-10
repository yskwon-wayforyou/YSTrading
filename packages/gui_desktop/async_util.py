"""Run asyncio coroutines from Qt slots (blocking, MVP)."""

from __future__ import annotations

import asyncio
from collections.abc import Coroutine
from typing import TypeVar

T = TypeVar("T")


def run_blocking(coro: Coroutine[None, None, T]) -> T:
    return asyncio.run(coro)

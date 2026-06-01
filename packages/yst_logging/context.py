"""correlation_id propagation — OPS-003 §6."""

from __future__ import annotations

import contextvars
from typing import Optional

_correlation_id: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "correlation_id",
    default=None,
)


def set_correlation_id(
    value: str,
    *,
    push: bool = False,
) -> Optional[contextvars.Token[Optional[str]]]:
    if not value or not value.strip():
        raise ValueError("correlation_id must be non-empty")
    if push:
        return _correlation_id.set(value)
    _correlation_id.set(value)
    return None


def reset_correlation_id(token: contextvars.Token[Optional[str]]) -> None:
    _correlation_id.reset(token)


def get_correlation_id() -> Optional[str]:
    return _correlation_id.get()


def clear_correlation_id() -> None:
    _correlation_id.set(None)

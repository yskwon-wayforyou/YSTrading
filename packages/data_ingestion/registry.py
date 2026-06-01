"""Data source registry — INT-001 §4.1."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

FetchFn = Callable[..., Any]


@dataclass
class FetchResult:
    source_id: str
    rows: list[dict[str, Any]]
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class DataSourceRegistry:
    _adapters: dict[str, FetchFn] = field(default_factory=dict)

    def register(self, source_id: str, adapter: FetchFn) -> None:
        self._adapters[source_id] = adapter

    def fetch(self, source_id: str, **kwargs: Any) -> FetchResult:
        fn = self._adapters.get(source_id)
        if fn is None:
            raise KeyError(f"unknown source {source_id}")
        rows = fn(**kwargs)
        if isinstance(rows, FetchResult):
            return rows
        return FetchResult(source_id=source_id, rows=list(rows), meta=kwargs)

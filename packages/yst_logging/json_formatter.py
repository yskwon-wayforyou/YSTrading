"""JSON Lines log formatter — OPS-003 §3.1."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any

from yst_logging.context import get_correlation_id


def _component_from_logger(name: str) -> str:
    if not name:
        return "unknown"
    return name.split(".", 1)[0]


class JsonLineFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        ts = datetime.fromtimestamp(record.created, tz=timezone.utc).astimezone().isoformat(
            timespec="milliseconds"
        )
        payload: dict[str, Any] = {
            "ts": ts,
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
            "component": _component_from_logger(record.name),
        }
        cid = get_correlation_id()
        if cid:
            payload["correlation_id"] = cid
        profile = getattr(record, "yst_profile", None)
        if profile:
            payload["profile"] = profile
        symbol = getattr(record, "yst_symbol", None)
        if symbol:
            payload["symbol"] = symbol
        duration_ms = getattr(record, "yst_duration_ms", None)
        if duration_ms is not None:
            payload["duration_ms"] = duration_ms
        error_code = getattr(record, "yst_error_code", None)
        if error_code:
            payload["error_code"] = error_code
        extra = getattr(record, "yst_extra", None)
        if extra is not None:
            payload["extra"] = _safe_json(extra)
        return json.dumps(payload, ensure_ascii=False)


def _safe_json(value: Any) -> Any:
    try:
        json.dumps(value)
        return value
    except (TypeError, ValueError):
        if isinstance(value, dict):
            return {str(k): _safe_json(v) for k, v in value.items()}
        return repr(value)

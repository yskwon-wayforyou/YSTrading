"""NBDE tests for JSON log formatter — OPS-003 §3.1."""

from __future__ import annotations

import json
import logging

import pytest

from yst_logging.context import clear_correlation_id, set_correlation_id
from yst_logging.json_formatter import JsonLineFormatter


@pytest.mark.unit
class TestJsonFormatterNormal:
    def test_emits_required_fields(self) -> None:
        fmt = JsonLineFormatter()
        record = logging.LogRecord(
            name="kis_core.ws",
            level=logging.INFO,
            pathname="",
            lineno=1,
            msg="ws_connected",
            args=(),
            exc_info=None,
        )
        line = fmt.format(record)
        payload = json.loads(line)
        assert payload["level"] == "INFO"
        assert payload["logger"] == "kis_core.ws"
        assert payload["msg"] == "ws_connected"
        assert "ts" in payload
        assert payload["component"] == "kis_core"


@pytest.mark.unit
class TestJsonFormatterBoundary:
    def test_correlation_id_included_when_set(self) -> None:
        set_correlation_id("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee")
        try:
            fmt = JsonLineFormatter()
            record = logging.LogRecord(
                name="trading_modes.order",
                level=logging.WARN,
                pathname="",
                lineno=1,
                msg="stale_quote",
                args=(),
                exc_info=None,
            )
            payload = json.loads(fmt.format(record))
            assert payload["correlation_id"] == "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
        finally:
            clear_correlation_id()


@pytest.mark.unit
class TestJsonFormatterAbnormal:
    def test_extra_dict_serialized(self) -> None:
        fmt = JsonLineFormatter()
        record = logging.LogRecord(
            name="yst_ui",
            level=logging.INFO,
            pathname="",
            lineno=1,
            msg="screen",
            args=(),
            exc_info=None,
        )
        record.yst_extra = {"screen": "SCR-ORDER"}  # type: ignore[attr-defined]
        payload = json.loads(fmt.format(record))
        assert payload["extra"]["screen"] == "SCR-ORDER"


@pytest.mark.unit
class TestJsonFormatterExceptional:
    def test_non_serializable_extra_becomes_string(self) -> None:
        fmt = JsonLineFormatter()
        record = logging.LogRecord(
            name="yst_ui",
            level=logging.INFO,
            pathname="",
            lineno=1,
            msg="x",
            args=(),
            exc_info=None,
        )
        record.yst_extra = {"obj": object()}  # type: ignore[attr-defined]
        line = fmt.format(record)
        assert json.loads(line)["extra"]["obj"].startswith("<")

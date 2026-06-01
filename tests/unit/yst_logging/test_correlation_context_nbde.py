"""NBDE tests for correlation_id context — OPS-003 §6."""

from __future__ import annotations

import uuid

import pytest

from yst_logging.context import (
    clear_correlation_id,
    get_correlation_id,
    reset_correlation_id,
    set_correlation_id,
)


@pytest.mark.unit
class TestCorrelationNormal:
    def test_set_and_get_roundtrip(self) -> None:
        cid = str(uuid.uuid4())
        set_correlation_id(cid)
        try:
            assert get_correlation_id() == cid
        finally:
            clear_correlation_id()

    def test_clear_removes_value(self) -> None:
        set_correlation_id("abc")
        clear_correlation_id()
        assert get_correlation_id() is None


@pytest.mark.unit
class TestCorrelationBoundary:
    def test_short_uuid_string_accepted(self) -> None:
        set_correlation_id("12345678")
        try:
            assert get_correlation_id() == "12345678"
        finally:
            clear_correlation_id()


@pytest.mark.unit
class TestCorrelationAbnormal:
    def test_empty_string_rejected(self) -> None:
        with pytest.raises(ValueError, match="correlation_id"):
            set_correlation_id("")


@pytest.mark.unit
class TestCorrelationExceptional:
    def test_nested_contexts_isolated(self) -> None:
        set_correlation_id("outer")
        token = set_correlation_id("inner", push=True)
        try:
            assert get_correlation_id() == "inner"
        finally:
            assert token is not None
            reset_correlation_id(token)
        try:
            assert get_correlation_id() == "outer"
        finally:
            clear_correlation_id()

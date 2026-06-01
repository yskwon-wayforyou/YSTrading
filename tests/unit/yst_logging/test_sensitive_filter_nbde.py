"""NBDE tests for SensitiveFilter — OPS-003 §3.3."""

from __future__ import annotations

import pytest

from yst_logging.filters import SensitiveFilter


@pytest.fixture
def filt() -> SensitiveFilter:
    return SensitiveFilter()


@pytest.mark.unit
class TestSensitiveFilterNormal:
    def test_redacts_appsecret_in_message(self, filt: SensitiveFilter) -> None:
        record = _record("appsecret=abc123xyz")
        assert filt.filter(record)
        assert "[REDACTED]" in record.msg
        assert "abc123xyz" not in record.msg

    def test_redacts_authorization_header(self, filt: SensitiveFilter) -> None:
        record = _record("Authorization: Bearer tok123")
        assert filt.filter(record)
        assert "tok123" not in record.msg


@pytest.mark.unit
class TestSensitiveFilterBoundary:
    def test_masks_account_last_four_only(self, filt: SensitiveFilter) -> None:
        record = _record("account 1234567890 settled")
        assert filt.filter(record)
        assert "7890" in record.msg
        assert "123456" not in record.msg

    def test_empty_message_passes(self, filt: SensitiveFilter) -> None:
        record = _record("")
        assert filt.filter(record)
        assert record.msg == ""


@pytest.mark.unit
class TestSensitiveFilterAbnormal:
    def test_non_string_msg_still_filters(self, filt: SensitiveFilter) -> None:
        record = _record("%s", args=("access_token=leak",))
        assert filt.filter(record)
        assert "leak" not in str(record.msg)


@pytest.mark.unit
class TestSensitiveFilterExceptional:
    def test_filter_never_raises_on_weird_payload(self, filt: SensitiveFilter) -> None:
        record = _record("x" * 10_000 + " appkey=secret")
        assert filt.filter(record) is True


def _record(msg: str, args: tuple = ()) -> logging.LogRecord:
    import logging

    return logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg=msg,
        args=args,
        exc_info=None,
    )

"""NBDE — NlCommandService (UC-013)."""

from __future__ import annotations

import pytest

from trading_modes.nl_command.parser import NlCommandService


@pytest.mark.unit
class TestNlNormal:
    def test_parse_korean_buy(self) -> None:
        svc = NlCommandService()
        r = svc.parse("삼성전자 005930 10주 매수", channel="voice")
        assert r.intent is not None
        assert r.intent.side == "BUY"
        assert r.intent.qty == 10


@pytest.mark.unit
class TestNlBoundary:
    def test_parse_minimum_qty(self) -> None:
        svc = NlCommandService()
        r = svc.parse("005930 1주 매도")
        assert r.intent and r.intent.qty == 1


@pytest.mark.unit
class TestNlAbnormal:
    def test_empty_text(self) -> None:
        svc = NlCommandService()
        r = svc.parse("  ")
        assert r.requires_clarification


@pytest.mark.unit
class TestNlExceptional:
    def test_confirm_unknown_intent(self) -> None:
        from uuid import uuid4

        svc = NlCommandService()
        out = svc.confirm(uuid4(), correlation_id="c1")
        assert not out.success

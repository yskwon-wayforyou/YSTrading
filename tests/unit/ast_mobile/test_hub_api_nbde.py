"""NBDE tests for HubState NL and approvals endpoints — P5-02/03/07."""

from __future__ import annotations

import pytest

from ast_mobile.hub_api import HubState


@pytest.mark.unit
class TestHubApiNormal:
    def test_quote_delta_seq_increments(self) -> None:
        hub = HubState()
        a = hub.push_quote_delta("005930", {"px": 1})
        b = hub.push_quote_delta("005930", {"px": 2})
        assert b["seq"] == a["seq"] + 1

    def test_seed_approval_creates_pending(self) -> None:
        hub = HubState()
        seeded = hub.seed_approval()
        assert seeded["status"] == "PENDING"
        assert hub.list_approvals()


@pytest.mark.unit
class TestHubApiBoundary:
    def test_nl_parse_empty_requires_clarification(self) -> None:
        hub = HubState()
        out = hub.nl_parse({"text": "  "})
        assert out["requires_clarification"]


@pytest.mark.unit
class TestHubApiAbnormal:
    def test_nl_confirm_requires_intent_id(self) -> None:
        hub = HubState()
        out = hub.nl_confirm({"correlation_id": "c"})
        assert out["success"] is False


@pytest.mark.unit
class TestHubApiExceptional:
    def test_nl_parse_then_confirm_dry_run(self) -> None:
        hub = HubState()
        r = hub.nl_parse({"text": "005930 1주 매수", "channel": "text"})
        assert "intent" in r
        intent_id = r["intent"]["intent_id"]
        out = hub.nl_confirm({"intent_id": intent_id, "correlation_id": "cid"})
        assert out["success"] is True


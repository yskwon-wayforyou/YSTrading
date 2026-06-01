"""NBDE — Hub session auth (P5-01)."""

from __future__ import annotations

import pytest

from ast_mobile.hub_api import HubState
from ast_mobile.hub_auth import SessionTokenStore


@pytest.mark.unit
class TestHubAuthNormal:
    def test_issue_and_validate(self) -> None:
        store = SessionTokenStore(ttl_sec=10.0)
        tok = store.issue()
        assert store.validate(tok)


@pytest.mark.unit
class TestHubAuthAbnormal:
    def test_missing_token(self) -> None:
        assert not SessionTokenStore().validate(None)


@pytest.mark.unit
class TestHubApiNormal:
    def test_nl_parse_confirm_flow(self) -> None:
        hub = HubState()
        parsed = hub.nl_parse({"text": "005930 2주 매수"})
        assert parsed.get("intent")
        iid = parsed["intent"]["intent_id"]
        confirmed = hub.nl_confirm({"intent_id": iid, "correlation_id": "c-1"})
        assert confirmed["success"]


@pytest.mark.unit
class TestHubQuoteBoundary:
    def test_quote_seq_increments(self) -> None:
        hub = HubState()
        a = hub.push_quote_delta("005930", {"price": 1})
        b = hub.push_quote_delta("005930", {"price": 2})
        assert b["seq"] == a["seq"] + 1

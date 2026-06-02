"""NBDE — KisOrder adapter (UC-002)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from kis_core.config import ProfileKind
from kis_core.errors import ValidationError
from kis_core.risk_guard import RiskDenyError, RiskGuard
from trading_modes.adapters.kis_order import make_kis_order_submit
from trading_modes.domain.dtos import OrderResultDTO, SubmitOrderCommand


def _submit_cmd(**overrides) -> SubmitOrderCommand:
    base = dict(
        symbol="005930",
        side="BUY",
        qty=1,
        price=70000,
        profile="paper",
        correlation_id="cid-1",
        client_order_id="cid-1",
    )
    base.update(overrides)
    return SubmitOrderCommand(**base)


@pytest.mark.unit
class TestKisOrderAdapterNormal:
    def test_submit_success(self, monkeypatch) -> None:
        audits: list[tuple[str, dict]] = []

        async def _run(coro):
            return await coro

        prof = MagicMock()
        prof.kind = ProfileKind.PAPER
        prof.validate_host_alignment = MagicMock()

        class FakeClient:
            profile = prof

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return None

            post_json = AsyncMock(return_value={"rt_cd": "0", "msg1": "ok"})

        monkeypatch.setattr("trading_modes.adapters.kis_order.KisHttpClient", lambda _p: FakeClient())
        submit = make_kis_order_submit(
            run_blocking=lambda coro: __import__("asyncio").run(coro),
            build_profile=lambda: prof,
            get_account=lambda: ("12345678", "01"),
            risk_guard=RiskGuard(),
            quote_age_sec=lambda _s: 0.5,
            audit=lambda et, pl: audits.append((et, pl)),
        )
        out = submit(_submit_cmd())
        assert isinstance(out, OrderResultDTO)
        assert out.success
        assert audits and audits[0][0] == "order_response"


@pytest.mark.unit
class TestKisOrderAdapterBoundary:
    def test_risk_deny_returns_failure(self, monkeypatch) -> None:
        rg = RiskGuard()
        rg._seen_order_ids.add("dup-1")
        prof = MagicMock()
        prof.kind = ProfileKind.PAPER

        submit = make_kis_order_submit(
            run_blocking=lambda coro: __import__("asyncio").run(coro),
            build_profile=lambda: prof,
            get_account=lambda: ("12345678", "01"),
            risk_guard=rg,
            quote_age_sec=lambda _s: None,
            audit=lambda *_a: None,
        )
        out = submit(_submit_cmd(client_order_id="dup-1", correlation_id="dup-1"))
        assert not out.success
        assert "RG-08" in out.message


@pytest.mark.unit
class TestKisOrderAdapterAbnormal:
    def test_validation_error_from_kis(self) -> None:
        prof = MagicMock()
        prof.kind = ProfileKind.PAPER

        def _fail(_coro):
            raise ValidationError("bad qty")

        submit = make_kis_order_submit(
            run_blocking=_fail,
            build_profile=lambda: prof,
            get_account=lambda: ("12345678", "01"),
            risk_guard=RiskGuard(),
            quote_age_sec=lambda _s: None,
            audit=lambda *_a: None,
        )
        out = submit(_submit_cmd())
        assert not out.success


@pytest.mark.unit
class TestKisOrderAdapterExceptional:
    def test_risk_deny_error_type(self) -> None:
        with pytest.raises(RiskDenyError):
            RiskGuard().assert_allow(
                __import__("kis_core.risk_guard", fromlist=["OrderRiskContext"]).OrderRiskContext(
                    profile_kind=ProfileKind.LIVE,
                    client_order_id="x",
                    quote_age_sec=99.0,
                    live_trading_enabled=True,
                )
            )

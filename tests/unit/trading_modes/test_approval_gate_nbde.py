"""NBDE — ApprovalGate (UC-006)."""

from __future__ import annotations

from uuid import uuid4

import pytest

from trading_modes.approval_gate import ApprovalGate, ApprovalStatus
from trading_modes.domain.dtos import ActionProposalDTO


@pytest.mark.unit
class TestApprovalNormal:
    def test_submit_and_approve(self) -> None:
        gate = ApprovalGate(ttl_sec=60.0)
        p = ActionProposalDTO(side="BUY", confidence=0.7, model_version="t")
        pending = gate.submit_proposal(p)
        assert pending.status == ApprovalStatus.PENDING.value
        gate.approve(pending.request_id, channel="gui")
        assert gate.get(pending.request_id).status == ApprovalStatus.APPROVED.value


@pytest.mark.unit
class TestApprovalBoundary:
    def test_list_pending_only_active(self) -> None:
        gate = ApprovalGate()
        gate.submit_proposal(ActionProposalDTO(side="HOLD", confidence=0.5, model_version="t"))
        assert len(gate.list_pending()) == 1


@pytest.mark.unit
class TestApprovalAbnormal:
    def test_reject_unknown_raises(self) -> None:
        gate = ApprovalGate()
        with pytest.raises(ValueError):
            gate.approve(uuid4())


@pytest.mark.unit
class TestApprovalExceptional:
    def test_expire_pending(self) -> None:
        gate = ApprovalGate(ttl_sec=0.01)
        dto = gate.submit_proposal(ActionProposalDTO(side="SELL", confidence=0.6, model_version="t"))
        import time

        time.sleep(0.02)
        gate.list_pending()
        assert gate.get(dto.request_id).status == ApprovalStatus.EXPIRED.value

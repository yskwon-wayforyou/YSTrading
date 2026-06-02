"""NBDE safety tests for ApprovalGate behavior — UC-006/QS-004."""

from __future__ import annotations

import time
from uuid import uuid4

import pytest

from trading_modes.approval_gate import ApprovalGate, ApprovalStatus
from trading_modes.domain.dtos import ActionProposalDTO


@pytest.mark.unit
class TestApprovalSafetyNormal:
    def test_approve_requires_pending(self) -> None:
        gate = ApprovalGate()
        with pytest.raises(ValueError):
            gate.approve(uuid4())


@pytest.mark.unit
class TestApprovalSafetyBoundary:
    def test_approve_after_expire_raises(self) -> None:
        gate = ApprovalGate(ttl_sec=0.01)
        dto = gate.submit_proposal(ActionProposalDTO(side="HOLD", confidence=0.5, model_version="t"))
        time.sleep(0.02)
        gate.list_pending()  # expire
        assert gate.get(dto.request_id).status == ApprovalStatus.EXPIRED.value
        with pytest.raises(ValueError):
            gate.approve(dto.request_id)


@pytest.mark.unit
class TestApprovalSafetyAbnormal:
    def test_reject_sets_status(self) -> None:
        gate = ApprovalGate()
        dto = gate.submit_proposal(ActionProposalDTO(side="BUY", confidence=0.7, model_version="t"))
        gate.reject(dto.request_id, reason="no")
        assert gate.get(dto.request_id).status == ApprovalStatus.REJECTED.value


@pytest.mark.unit
class TestApprovalSafetyExceptional:
    def test_list_pending_expires_old(self) -> None:
        gate = ApprovalGate(ttl_sec=0.01)
        dto = gate.submit_proposal(ActionProposalDTO(side="SELL", confidence=0.6, model_version="t"))
        time.sleep(0.02)
        assert gate.list_pending() == []
        assert gate.get(dto.request_id).status == ApprovalStatus.EXPIRED.value


"""AI trade approval queue — UC-006, INT-001 §2.3."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Callable
from uuid import UUID, uuid4

from trading_modes.domain.dtos import ActionProposalDTO, ApprovalDTO


class ApprovalStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"


AuditFn = Callable[[str, dict], None]


@dataclass
class ApprovalGate:
    ttl_sec: float = 900.0
    _pending: dict[UUID, ApprovalDTO] = field(default_factory=dict)
    _audit: AuditFn | None = None

    def submit_proposal(self, proposal: ActionProposalDTO) -> ApprovalDTO:
        rid = uuid4()
        now = datetime.now(timezone.utc)
        dto = ApprovalDTO(
            request_id=rid,
            proposal=proposal,
            status=ApprovalStatus.PENDING.value,
            created_at=now,
            expires_at=now + timedelta(seconds=self.ttl_sec),
        )
        self._pending[rid] = dto
        if self._audit:
            self._audit("approval_pending", {"request_id": str(rid), "side": proposal.side})
        return dto

    def list_pending(self) -> list[ApprovalDTO]:
        self._expire_old()
        return [a for a in self._pending.values() if a.status == ApprovalStatus.PENDING.value]

    def approve(self, request_id: UUID, channel: str = "gui") -> None:
        self._expire_old()
        dto = self._require_pending(request_id)
        dto.status = ApprovalStatus.APPROVED.value
        if self._audit:
            self._audit("approval_approved", {"request_id": str(request_id), "channel": channel})

    def reject(self, request_id: UUID, reason: str) -> None:
        self._expire_old()
        dto = self._require_pending(request_id)
        dto.status = ApprovalStatus.REJECTED.value
        if self._audit:
            self._audit("approval_rejected", {"request_id": str(request_id), "reason": reason})

    def get(self, request_id: UUID) -> ApprovalDTO | None:
        self._expire_old()
        return self._pending.get(request_id)

    def _require_pending(self, request_id: UUID) -> ApprovalDTO:
        dto = self._pending.get(request_id)
        if dto is None or dto.status != ApprovalStatus.PENDING.value:
            raise ValueError("approval not pending")
        return dto

    def _expire_old(self) -> None:
        now = datetime.now(timezone.utc)
        for _rid, dto in list(self._pending.items()):
            if dto.expires_at and now >= dto.expires_at and dto.status == ApprovalStatus.PENDING.value:
                dto.status = ApprovalStatus.EXPIRED.value

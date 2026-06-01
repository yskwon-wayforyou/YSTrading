"""Hub API helpers — approvals, quote push seq, NL routes (P5-02~07)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from trading_modes.approval_gate import ApprovalGate
from trading_modes.domain.dtos import ActionProposalDTO, new_correlation_id
from trading_modes.nl_command.parser import NlCommandService


@dataclass
class HubState:
    approval_gate: ApprovalGate = field(default_factory=ApprovalGate)
    nl: NlCommandService = field(default_factory=NlCommandService)
    quote_seq: int = 0
    last_quotes: dict[str, dict[str, Any]] = field(default_factory=dict)

    def push_quote_delta(self, symbol: str, payload: dict[str, Any]) -> dict[str, Any]:
        self.quote_seq += 1
        msg = {"seq": self.quote_seq, "symbol": symbol, **payload}
        self.last_quotes[symbol] = msg
        return msg

    def list_approvals(self) -> list[dict[str, Any]]:
        return [
            {
                "request_id": str(a.request_id),
                "status": a.status,
                "side": a.proposal.side,
                "confidence": a.proposal.confidence,
            }
            for a in self.approval_gate.list_pending()
        ]

    def nl_parse(self, body: dict[str, Any]) -> dict[str, Any]:
        text = str(body.get("text", ""))
        channel = body.get("channel", "text")
        locale = body.get("locale", "ko-KR")
        result = self.nl.parse(text, channel=channel, locale=locale)
        out: dict[str, Any] = {
            "requires_clarification": result.requires_clarification,
            "requires_confirm": result.requires_confirm,
            "clarification": result.clarification,
            "candidates": result.candidates,
        }
        if result.intent:
            out["intent"] = {
                "intent_id": str(result.intent.intent_id),
                "symbol": result.intent.symbol,
                "side": result.intent.side,
                "qty": result.intent.qty,
            }
        return out

    def nl_confirm(self, body: dict[str, Any]) -> dict[str, Any]:
        iid = body.get("intent_id")
        cid = str(body.get("correlation_id") or new_correlation_id())
        if not iid:
            return {"success": False, "message": "intent_id required"}
        result = self.nl.confirm(UUID(str(iid)), correlation_id=cid)
        return {"success": result.success, "message": result.message, "client_order_id": result.client_order_id}

    def seed_approval(self, proposal: ActionProposalDTO | None = None) -> dict[str, Any]:
        p = proposal or ActionProposalDTO(side="HOLD", confidence=0.5, model_version="demo")
        dto = self.approval_gate.submit_proposal(p)
        return {"request_id": str(dto.request_id), "status": dto.status}

    @staticmethod
    def json_response(obj: dict[str, Any]) -> bytes:
        return json.dumps(obj, ensure_ascii=False).encode("utf-8")

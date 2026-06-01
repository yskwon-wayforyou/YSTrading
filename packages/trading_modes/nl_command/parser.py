"""Natural-language / voice command parse & confirm — UC-013, INT-001 §7."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable, Literal
from uuid import UUID, uuid4

from trading_modes.domain.dtos import OrderResultDTO, ParsedTradeIntentDTO, ParseResultDTO, SubmitOrderCommand

_SIDE_RE = re.compile(r"(매수|삽|buy|매도|팔|sell)", re.I)
_QTY_RE = re.compile(r"(\d+)\s*주")
_SYMBOL_RE = re.compile(r"([0-9]{6})")


@dataclass
class NlCommandService:
    _intents: dict[UUID, ParsedTradeIntentDTO] = field(default_factory=dict)
    _confirmed: set[UUID] = field(default_factory=set)

    def parse(
        self,
        text: str,
        *,
        channel: Literal["voice", "text"] = "text",
        locale: str = "ko-KR",
    ) -> ParseResultDTO:
        _ = channel, locale
        t = text.strip()
        if not t:
            return ParseResultDTO(requires_clarification=True, clarification="명령을 입력해 주세요.")

        side_match = _SIDE_RE.search(t)
        qty_match = _QTY_RE.search(t)
        sym_match = _SYMBOL_RE.search(t)

        if not side_match:
            return ParseResultDTO(
                requires_clarification=True,
                clarification="매수 또는 매도를 말씀해 주세요.",
            )
        side_raw = side_match.group(1).lower()
        side: Literal["BUY", "SELL"] = "BUY" if side_raw in ("매수", "삽", "buy") else "SELL"

        if not sym_match:
            return ParseResultDTO(
                requires_clarification=True,
                clarification="종목 코드(6자리)를 말씀해 주세요.",
                candidates=["005930", "000660"],
            )

        qty = int(qty_match.group(1)) if qty_match else 0
        if qty <= 0:
            return ParseResultDTO(
                requires_clarification=True,
                clarification="몇 주인지 말씀해 주세요.",
            )

        intent = ParsedTradeIntentDTO(
            intent_id=uuid4(),
            symbol=sym_match.group(1),
            side=side,
            qty=qty,
        )
        self._intents[intent.intent_id] = intent
        return ParseResultDTO(intent=intent, requires_confirm=True)

    def get_intent(self, intent_id: UUID) -> ParsedTradeIntentDTO | None:
        return self._intents.get(intent_id)

    def confirm(
        self,
        intent_id: UUID,
        *,
        correlation_id: str,
        submit: Callable[[SubmitOrderCommand], OrderResultDTO] | None = None,
        default_price: int = 0,
    ) -> OrderResultDTO:
        if intent_id in self._confirmed:
            return OrderResultDTO(success=False, message="already confirmed")
        intent = self._intents.get(intent_id)
        if intent is None:
            return OrderResultDTO(success=False, message="unknown intent")
        if submit is None:
            self._confirmed.add(intent_id)
            return OrderResultDTO(success=True, message="confirmed (dry-run)", client_order_id=correlation_id)

        price = intent.price if intent.price and intent.price > 0 else default_price
        if price <= 0:
            return OrderResultDTO(success=False, message="price required for live submit")

        cmd = SubmitOrderCommand(
            symbol=intent.symbol,
            side=intent.side,
            qty=intent.qty,
            price=price,
            correlation_id=correlation_id,
            client_order_id=correlation_id,
        )
        result = submit(cmd)
        self._confirmed.add(intent_id)
        return result

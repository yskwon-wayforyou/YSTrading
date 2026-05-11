import pytest

from kis_core.config import KisProfile, ProfileKind
from kis_core.errors import ValidationError as KISValidationError
from kis_core.services.order import OrderSide, StockOrderIntent
from kis_core.services.orders import OrderService
from support.fake_client import FakeKisClient


class OrderingFake(FakeKisClient):
    calls: list

    def __init__(self, profile: KisProfile):
        super().__init__(profile, token="t")
        self.calls = []

    async def post_json(self, path, *, tr_id, body=None, headers=None):
        self.calls.append((path, tr_id, body))
        return {"rt_cd": "0", "msg1": "ok"}


@pytest.mark.asyncio
async def test_live_order_blocked_without_confirm() -> None:
    profile = KisProfile(
        kind=ProfileKind.LIVE,
        base_url="https://live.mock.test",
        app_key="k",
        app_secret="s",
    )
    client = OrderingFake(profile)
    svc = OrderService(client=client)
    intent = StockOrderIntent(symbol="005930", quantity=1, limit_price=70000)
    with pytest.raises(KISValidationError):
        await svc.place_cash_limit(intent, OrderSide.BUY, tr_buy="TB", tr_sell="TS", live_confirm=None)


@pytest.mark.asyncio
async def test_paper_order_no_live_gate() -> None:
    profile = KisProfile(
        kind=ProfileKind.PAPER,
        base_url="https://paper.mock.test",
        app_key="k",
        app_secret="s",
    )
    client = OrderingFake(profile)
    svc = OrderService(client=client)
    intent = StockOrderIntent(symbol="005930", quantity=1, limit_price=70000)
    out = await svc.place_cash_limit(
        intent,
        OrderSide.BUY,
        tr_buy="VTTC0802U",
        tr_sell="VTTC0801U",
        cano="12345678",
        acnt_prdt_cd="01",
    )
    assert out["rt_cd"] == "0"
    assert client.calls
    _path, _tr_id, body = client.calls[-1]
    assert body is not None
    assert body.get("CANO") == "12345678"
    assert body.get("ACNT_PRDT_CD") == "01"

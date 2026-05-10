"""Tier_A: 국내 주식 현재가(표준 REST) 요청 헬퍼."""

from __future__ import annotations

from typing import Any

from kis_core.client import KisHttpClient
from kis_core.domestic import tr_registry as tr_reg


async def inquire_price_snapshot(
    cli: KisHttpClient,
    *,
    symbol: str,
    mrkt_div: str = "J",
) -> dict[str, Any]:
    """`inquire-price` 조회 결과 전체(dict)."""

    tr_id = tr_reg.tr_inquire_security_price(cli.profile.kind)
    params = {
        "FID_COND_MRKT_DIV_CODE": mrkt_div,
        "FID_INPUT_ISCD": symbol.strip(),
    }
    return await cli.get_json(tr_reg.INQUIRE_PRICE_PATH, tr_id=tr_id, params=params)

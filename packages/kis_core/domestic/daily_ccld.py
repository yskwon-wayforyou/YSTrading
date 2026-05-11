"""국내 주식 일별 주문체결 조회(inquire-daily-ccld) — 포털 파라미터와 대조."""

from __future__ import annotations

from kis_core.client import KisHttpClient
from kis_core.domestic import tr_registry as tr_reg


async def inquire_daily_order_conclusion(
    cli: KisHttpClient,
    *,
    cano: str,
    acnt_prdt_cd: str,
    start_date: str,
    end_date: str,
    ccld_dvsn: str = "00",
    pdno: str = "",
    sll_buy_dvsn_cd: str = "00",
    ctx_area_fk100: str = "",
    ctx_area_nk100: str = "",
) -> dict:
    """``CCLD_DVSN``: 00 전체 · 01 체결 · 02 미체결(포털 기준 우선 검증).

    날짜는 ``YYYYMMDD``.
    """

    tr_id = tr_reg.tr_inquire_daily_ccld(cli.profile.kind)
    params = {
        "CANO": cano.strip(),
        "ACNT_PRDT_CD": acnt_prdt_cd.strip() or "01",
        "INQR_STRT_DT": start_date,
        "INQR_END_DT": end_date,
        "SLL_BUY_DVSN_CD": sll_buy_dvsn_cd,
        "INQR_DVSN": "00",
        "PDNO": pdno.strip(),
        "CCLD_DVSN": ccld_dvsn,
        "ORD_GNO_BRNO": "",
        "ODNO": "",
        "INQR_DVSN_3": "00",
        "INQR_DVSN_1": "",
        "CTX_AREA_FK100": ctx_area_fk100,
        "CTX_AREA_NK100": ctx_area_nk100,
    }
    return await cli.get_json(tr_reg.INQUIRE_DAILY_CCLD_PATH, tr_id=tr_id, params=params)

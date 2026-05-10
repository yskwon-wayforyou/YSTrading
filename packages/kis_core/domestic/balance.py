"""국내 주식 계좌·잔고 조회 스텁 — 경로/TR_ID는 개발자 포털과 반드시 대조."""

from __future__ import annotations

from kis_core.client import KisHttpClient
from kis_core.config import ProfileKind
from kis_core.domestic import tr_registry as tr_reg

INTEGRATED_BALANCE_PATH = tr_reg.INQUIRE_INTEGRATED_BALANCE_PATH


def balance_tr_id(kind: ProfileKind) -> str:
    """잔고(주식통합) 조회 TR — 포털의 모의/실 표와 맞출 것."""
    return tr_reg.tr_inquire_integrated_balance(kind)


async def inquire_integrated_balance(
    cli: KisHttpClient,
    *,
    cano: str,
    acnt_prdt_cd: str,
    inquire_dvsn: str = "02",
) -> dict:
    tr_id = balance_tr_id(cli.profile.kind)
    params = {
        "CANO": cano,
        "ACNT_PRDT_CD": acnt_prdt_cd,
        "INQR_DVSN": inquire_dvsn,
        "UNPR_DVSN": "01",
        "FUND_STTL_ICLD_YN": "N",
        "FNCG_AMT_AUTO_RDPT_YN": "N",
        "PRCS_DVSN": "01",
        "CTX_AREA_FK100": "",
        "CTX_AREA_NK100": "",
    }
    return await cli.get_json(INTEGRATED_BALANCE_PATH, tr_id=tr_id, params=params)

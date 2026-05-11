"""inquire-daily-ccld 응답 → 표 행 (방어적 파싱)."""

from __future__ import annotations

from typing import Any


def _pick(d: dict[Any, Any], *candidates: str) -> str:
    dk = {str(k).strip().upper(): v for k, v in d.items()}
    for c in candidates:
        k = c.strip().upper()
        if k in dk and dk[k] not in (None, ""):
            return str(dk[k])
    return ""


def summarize_daily_ccld_for_table(api: dict[str, Any]) -> tuple[list[str], list[list[str]]]:
    """(헤더, 행들) — API 필드 명이 버전별로 다를 수 있어 복수 후보를 둔다."""

    hdr = [
        "종목코드",
        "종목명",
        "주문일",
        "주문번호",
        "매매",
        "주문가",
        "주문수량",
        "체결수량",
        "체결단가",
        "체결금액",
        "거부여부",
    ]
    rows_raw = api.get("output1")
    if not isinstance(rows_raw, list):
        return hdr, []

    out: list[list[str]] = []
    for it in rows_raw[:200]:
        if not isinstance(it, dict):
            continue
        pdno = _pick(it, "pdno", "PDNO")
        name = _pick(it, "prdt_name", "PRDT_NAME", "prdtabbrv")
        od = _pick(it, "ord_dt", "ORD_DT", "bst_ord_dt")
        ono = _pick(it, "odno", "ODNO", "orgn_odno")
        sb = _pick(it, "sll_buy_dvsn_cd", "SLL_BUY_DVSN_CD", "sll_buy_tp")
        qty = _pick(it, "ord_qty", "ORD_QTY", "ord_qty1")
        upr = _pick(it, "ord_unpr", "ORD_UNPR", "bst_ord_unpr")
        cq = _pick(it, "tot_ccld_qty", "CCLD_QTY", "ccld_qty", "TOTAL_QTY")
        cu = _pick(it, "avg_ccld_unpr", "AVG_CCLD_UNPR", "ccld_unpr", "CCLD_UNPR")
        camt = _pick(it, "ccld_amt", "CCLD_AMT", "evlu_amt")
        rj = _pick(it, "rjct_rson", "RJCT_RSON", "ordr_able_yn", "ORDR_ABLE_YN")
        out.append([pdno, name, od, ono, sb, upr, qty, cq, cu, camt, rj])
    return hdr, out

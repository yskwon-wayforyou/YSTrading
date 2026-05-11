"""통합잔고 REST 스냅샷 → 현황 KPI·보유 목록(방어적 파싱). doc/28 AC-HOME 참조."""

from __future__ import annotations

from typing import Any


def normalize_domestic_symbol(text: str) -> str:
    """숫자만 추려 6자리 종목코드 근사(leading zero 보정).

    예: ``5930`` → ``005930``, ``005930`` → ``005930``.
    """

    digits = "".join(c for c in text if c.isdigit())
    if not digits:
        return ""
    tail = digits[-6:]
    return tail.zfill(6)


def _pick(d: dict[Any, Any], *candidates: str) -> str:
    dk = {str(k).strip().upper(): v for k, v in d.items()}
    for c in candidates:
        k = c.strip().upper()
        if k in dk and dk[k] not in (None, ""):
            return str(dk[k])
    return ""


def summarize_balance_for_ui(api: dict[str, Any]) -> tuple[dict[str, str], list[dict[str, str]]]:
    """KPI 라벨(가능하면)·보유 목록 각 행 {컬럼: 표시값}."""

    kpis: dict[str, str] = {}
    holdings: list[dict[str, str]] = []

    o2 = api.get("output2")
    if isinstance(o2, dict):
        cand = (
            ("예수금(추정)", "dnca_tot_amt", "DNCA_TOT_AMT", "tot_dncl_amt", "TOTAL_EVLU_AMT"),
            ("총평가(추정)", "tot_evlu_amt", "TOTAL_EVLU_AMT", "scts_evlu_amt"),
            ("추정손익(추정)", "evlu_pfls_smtl_amt", "EVLU_PFLS_AMT", "pftrt"),
        )
        for label, *keys in cand:
            v = ""
            for key in keys:
                v = _pick(o2, key)
                if v:
                    break
            if v:
                kpis[label] = v

    elif isinstance(o2, list) and o2 and isinstance(o2[0], dict):
        blk = o2[0]
        for label, key in (
            ("예수금(추정)", "dnca_tot_amt"),
            ("총평가(추정)", "tot_evlu_amt"),
        ):
            v = _pick(blk, key, key.upper())
            if v:
                kpis[label] = v

    rows = api.get("output1")
    if isinstance(rows, list):
        for it in rows:
            if not isinstance(it, dict):
                continue
            code = _pick(it, "pdno", "PDNO", "prdt_cd", "PRDT_CD")
            name = _pick(it, "prdt_name", "PRDT_NAME", "종목명")
            qty = _pick(it, "hldg_qty", "HLDG_QTY", "hldg_qty2")
            avg = _pick(it, "pchs_avg_pric", "PCHS_AVG_PRIC", "avg_prc")
            prpr = _pick(it, "prpr", "PRPR", "stck_prpr", "STCK_PRPR")
            ev = _pick(it, "evlu_amt", "EVLU_AMT", "EVLU_AMT2", "evlu_evlu_amt")
            holdings.append(
                {
                    "종목코드": code or "—",
                    "종목명": name or "—",
                    "보유수량": qty or "—",
                    "평균매입": avg or "—",
                    "현재가": prpr or "—",
                    "평가금액": ev or "—",
                },
            )

    return kpis, holdings


def extract_quote_int(output: dict[str, Any], *keys: str) -> int | None:
    raw = _pick(output, *keys).replace(",", "").strip()
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def extract_quote_display(output: dict[str, Any], *keys: str) -> str:
    v = _pick(output, *keys)
    return v if v else "—"

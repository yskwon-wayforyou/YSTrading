"""공개 폴링 API — 지수 등(비영업·약관 사용자 책임)."""

from __future__ import annotations

import httpx

NAVER_INDEX_URL = "https://polling.finance.naver.com/api/realtime?query=SERVICE_INDEX:KOSPI,KOSDAQ"
FRANKFURTER_USD_KRW_URL = "https://api.frankfurter.app/latest?from=USD&to=KRW"


def fetch_naver_kospi_kosdaq_indices(*, timeout: float = 8.0) -> dict[str, float]:
    """`KOSPI`,`KOSDAQ` 키 — 지수 레벨(소수 허용). `nv`/100 근사."""

    out: dict[str, float] = {}
    resp = httpx.get(NAVER_INDEX_URL, timeout=timeout)
    resp.raise_for_status()
    payload = resp.json()
    areas = (payload.get("result") or {}).get("areas") or []
    for area in areas:
        for row in area.get("datas") or []:
            cd = row.get("cd")
            nv = row.get("nv")
            if cd not in ("KOSPI", "KOSDAQ"):
                continue
            try:
                out[str(cd)] = float(nv) / 100.0
            except (TypeError, ValueError):
                continue
    return out


def fetch_frankfurter_usd_krw(*, timeout: float = 8.0) -> float | None:
    """USD→KRW 대략치(약관·한도 사용자 책임)."""

    resp = httpx.get(FRANKFURTER_USD_KRW_URL, timeout=timeout)
    resp.raise_for_status()
    payload = resp.json()
    rates = payload.get("rates") if isinstance(payload.get("rates"), dict) else {}
    try:
        v = rates.get("KRW")  # type: ignore[arg-type]
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None

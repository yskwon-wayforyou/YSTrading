"""네이버 지수 폴링 JSON 파스 (계약 형태 검증)."""

import httpx
import pytest
import respx

from gui_desktop.markets_snapshot import (
    FRANKFURTER_USD_KRW_URL,
    NAVER_INDEX_URL,
    fetch_frankfurter_usd_krw,
    fetch_naver_kospi_kosdaq_indices,
)


@respx.mock
def test_fetch_naver_indices_maps_nv() -> None:
    payload = {
        "resultCode": "success",
        "result": {
            "areas": [
                {
                    "name": "SERVICE_INDEX",
                    "datas": [
                        {"cd": "KOSPI", "nv": 250000},
                        {"cd": "KOSDAQ", "nv": 80000},
                    ],
                },
            ],
        },
    }
    route = respx.get(NAVER_INDEX_URL).mock(return_value=httpx.Response(200, json=payload))

    got = fetch_naver_kospi_kosdaq_indices(timeout=5.0)
    assert route.called
    assert got["KOSPI"] == pytest.approx(2500.0)
    assert got["KOSDAQ"] == pytest.approx(800.0)


@respx.mock
def test_fetch_frankfurter_usd_krw() -> None:
    payload = {"amount": 1.0, "base": "USD", "date": "2026-05-09", "rates": {"KRW": 1392.71}}
    route = respx.get(FRANKFURTER_USD_KRW_URL).mock(return_value=httpx.Response(200, json=payload))

    got = fetch_frankfurter_usd_krw(timeout=5.0)
    assert route.called
    assert got == pytest.approx(1392.71)

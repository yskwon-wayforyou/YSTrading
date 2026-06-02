"""OpenDART 공시 조회 클라이언트."""

from __future__ import annotations

import json
import os
import zipfile
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

import httpx

from gui_desktop.balance_summary import normalize_domestic_symbol
from gui_desktop.symbol_master import dart_corp_cache_path

DART_BASE = "https://opendart.fss.or.kr/api"


@dataclass(frozen=True)
class DartCorp:
    corp_code: str
    corp_name: str
    stock_code: str
    modify_date: str = ""


@dataclass(frozen=True)
class DisclosureItem:
    corp_name: str
    report_name: str
    receipt_no: str
    receipt_date: str
    submitter: str = ""

    @property
    def url(self) -> str:
        return f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={self.receipt_no}"


def resolve_dart_api_key() -> str:
    """Resolve OpenDART API key without persisting plaintext.

    Priority:
    1) Env: DART_CRTFC_KEY / DART_API_KEY
    2) Encrypted user-local vault (requires AST_KIS_VAULT_KEY): ~/.YSTrading/kis_vault.enc
    """

    env = (os.environ.get("DART_CRTFC_KEY") or os.environ.get("DART_API_KEY") or "").strip()
    if env:
        return env
    try:
        from kis_core.kis_vault import get_dart_api_key

        return get_dart_api_key()
    except Exception:
        return ""


def parse_corp_code_zip(raw: bytes) -> list[DartCorp]:
    with zipfile.ZipFile(BytesIO(raw)) as zf:
        names = zf.namelist()
        xml_name = next((n for n in names if n.lower().endswith(".xml")), names[0])
        xml = zf.read(xml_name)
    root = ElementTree.fromstring(xml)
    out: list[DartCorp] = []
    for node in root.findall(".//list"):
        corp_code = (node.findtext("corp_code") or "").strip()
        corp_name = (node.findtext("corp_name") or "").strip()
        stock_code = normalize_domestic_symbol((node.findtext("stock_code") or "").strip())
        modify_date = (node.findtext("modify_date") or "").strip()
        if corp_code and corp_name and len(stock_code) == 6 and stock_code != "000000":
            out.append(DartCorp(corp_code, corp_name, stock_code, modify_date))
    return out


def save_corp_cache(items: list[DartCorp], *, path: Path | None = None) -> Path:
    p = path or dart_corp_cache_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema": 1,
        "source": "opendart.corpCode",
        "items": [
            {
                "corp_code": x.corp_code,
                "corp_name": x.corp_name,
                "stock_code": x.stock_code,
                "modify_date": x.modify_date,
            }
            for x in items
        ],
    }
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


def load_corp_cache(*, path: Path | None = None) -> list[DartCorp]:
    p = path or dart_corp_cache_path()
    try:
        blob = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, TypeError):
        return []
    rows = blob.get("items") if isinstance(blob, dict) else blob
    if not isinstance(rows, list):
        return []
    out: list[DartCorp] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        stock_code = normalize_domestic_symbol(str(row.get("stock_code", "")).strip())
        corp_code = str(row.get("corp_code", "")).strip()
        corp_name = str(row.get("corp_name", "")).strip()
        if corp_code and corp_name and len(stock_code) == 6:
            out.append(
                DartCorp(
                    corp_code=corp_code,
                    corp_name=corp_name,
                    stock_code=stock_code,
                    modify_date=str(row.get("modify_date", "")).strip(),
                ),
            )
    return out


def fetch_corp_codes(*, api_key: str | None = None, timeout: float = 20.0) -> list[DartCorp]:
    key = (api_key or resolve_dart_api_key()).strip()
    if not key:
        raise RuntimeError("DART API 키가 없습니다. DART_CRTFC_KEY 또는 DART_API_KEY를 설정하세요.")
    with httpx.Client(timeout=timeout) as client:
        resp = client.get(f"{DART_BASE}/corpCode.xml", params={"crtfc_key": key})
        resp.raise_for_status()
        items = parse_corp_code_zip(resp.content)
    save_corp_cache(items)
    return items


def ensure_corp_codes(*, api_key: str | None = None, refresh: bool = False) -> list[DartCorp]:
    cached = [] if refresh else load_corp_cache()
    if cached:
        return cached
    return fetch_corp_codes(api_key=api_key)


def find_corp_by_stock_code(stock_code: str) -> DartCorp | None:
    code = normalize_domestic_symbol(stock_code)
    for item in load_corp_cache():
        if item.stock_code == code:
            return item
    return None


def default_date_range(days: int = 120) -> tuple[str, str]:
    today = date.today()
    start = today - timedelta(days=days)
    return start.strftime("%Y%m%d"), today.strftime("%Y%m%d")


def parse_disclosure_items(payload: dict[str, Any]) -> list[DisclosureItem]:
    rows = payload.get("list")
    if not isinstance(rows, list):
        return []
    out: list[DisclosureItem] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        receipt_no = str(row.get("rcept_no", "")).strip()
        if not receipt_no:
            continue
        out.append(
            DisclosureItem(
                corp_name=str(row.get("corp_name", "")).strip(),
                report_name=str(row.get("report_nm", "")).strip(),
                receipt_no=receipt_no,
                receipt_date=str(row.get("rcept_dt", "")).strip(),
                submitter=str(row.get("flr_nm", "")).strip(),
            ),
        )
    return out


def fetch_disclosures(
    *,
    corp_code: str,
    api_key: str | None = None,
    bgn_de: str | None = None,
    end_de: str | None = None,
    page_count: int = 30,
    timeout: float = 20.0,
) -> list[DisclosureItem]:
    key = (api_key or resolve_dart_api_key()).strip()
    if not key:
        raise RuntimeError("DART API 키가 없습니다. DART_CRTFC_KEY 또는 DART_API_KEY를 설정하세요.")
    if bgn_de is None or end_de is None:
        bgn_de, end_de = default_date_range()
    params = {
        "crtfc_key": key,
        "corp_code": corp_code,
        "bgn_de": bgn_de,
        "end_de": end_de,
        "page_no": "1",
        "page_count": str(page_count),
    }
    with httpx.Client(timeout=timeout) as client:
        resp = client.get(f"{DART_BASE}/list.json", params=params)
        resp.raise_for_status()
        payload = resp.json()
    if not isinstance(payload, dict):
        raise RuntimeError("DART 응답 형식이 올바르지 않습니다.")
    status = str(payload.get("status", "")).strip()
    if status and status not in {"000", "013"}:
        msg = str(payload.get("message") or payload)
        raise RuntimeError(f"DART 오류: {msg}")
    return parse_disclosure_items(payload)


def disclosure_to_row(item: DisclosureItem) -> dict[str, str]:
    row = asdict(item)
    row["url"] = item.url
    return row

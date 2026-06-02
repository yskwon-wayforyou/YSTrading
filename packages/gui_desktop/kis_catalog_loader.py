"""Load generated KIS OpenAPI catalog JSON for UI hub."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class KisApiCatalogEntry:
    api_id: str
    category: str
    status: str
    screen: str
    method: str
    path: str
    title_ko: str
    official_url: str
    code: str = ""


def catalog_json_path() -> Path:
    here = Path(__file__).resolve()
    for base in (here.parents[2], here.parents[1]):
        p = base / "resources" / "kis_openapi_catalog.json"
        if p.is_file():
            return p
    return here.parents[2] / "resources" / "kis_openapi_catalog.json"


def load_catalog_entries() -> list[KisApiCatalogEntry]:
    p = catalog_json_path()
    if not p.is_file():
        return []
    raw = json.loads(p.read_text(encoding="utf-8"))
    cats = raw.get("categories")
    if not isinstance(cats, dict):
        return []
    out: list[KisApiCatalogEntry] = []
    for cat, block in cats.items():
        if not isinstance(block, dict):
            continue
        apis = block.get("apis")
        if not isinstance(apis, list):
            continue
        for row in apis:
            if not isinstance(row, dict):
                continue
            out.append(
                KisApiCatalogEntry(
                    api_id=str(row.get("api_id", "")),
                    category=str(cat),
                    status=str(row.get("status", "catalog_only")),
                    screen=str(row.get("screen", "")),
                    method=str(row.get("method", "")),
                    path=str(row.get("path", "")),
                    title_ko=str(row.get("title_ko", "")),
                    official_url=str(row.get("official_url", "")),
                    code=str(row.get("code", "")),
                ),
            )
    return out

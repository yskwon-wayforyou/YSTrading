"""RSS adapter (no extra deps) — P3-03 / UC-012.

Keeps parsing minimal and deterministic for tests and offline use.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any


def parse_rss_items(xml_text: str, *, limit: int = 10, source: str = "RSS") -> list[dict[str, Any]]:
    if limit <= 0:
        return []
    root = ET.fromstring(xml_text)
    items = root.findall("./channel/item")
    out: list[dict[str, Any]] = []
    for it in items[:limit]:
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        pub_date = (it.findtext("pubDate") or "").strip()
        out.append({"title": title, "link": link, "pub_date": pub_date, "source": source})
    return out


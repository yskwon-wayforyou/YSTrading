"""종목 뉴스 조회(공개 RSS 기반)."""

from __future__ import annotations

from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from typing import Any
from urllib.parse import quote_plus
from xml.etree import ElementTree

import httpx


@dataclass(frozen=True)
class NewsItem:
    title: str
    source: str
    published: str
    url: str


def parse_google_news_rss(xml_text: str, *, limit: int = 30) -> list[NewsItem]:
    root = ElementTree.fromstring(xml_text.encode("utf-8"))
    out: list[NewsItem] = []
    for item in root.findall(".//item")[:limit]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub = (item.findtext("pubDate") or "").strip()
        source = ""
        src_node = item.find("source")
        if src_node is not None and src_node.text:
            source = src_node.text.strip()
        published = pub
        if pub:
            try:
                published = parsedate_to_datetime(pub).strftime("%Y-%m-%d %H:%M")
            except (TypeError, ValueError):
                published = pub
        if title and link:
            out.append(NewsItem(title=title, source=source, published=published, url=link))
    return out


def fetch_stock_news(query: str, *, timeout: float = 12.0, limit: int = 30) -> list[NewsItem]:
    q = quote_plus(f"{query} 주식 OR 공시")
    url = f"https://news.google.com/rss/search?q={q}&hl=ko&gl=KR&ceid=KR:ko"
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        resp = client.get(url)
        resp.raise_for_status()
    return parse_google_news_rss(resp.text, limit=limit)


def news_to_row(item: NewsItem) -> dict[str, Any]:
    return {
        "title": item.title,
        "source": item.source,
        "published": item.published,
        "url": item.url,
    }

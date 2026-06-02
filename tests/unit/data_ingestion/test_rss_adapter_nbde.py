"""NBDE tests for RSS adapter parsing — P3-03 / UC-012."""

from __future__ import annotations

import pytest

from data_ingestion.rss_adapter import parse_rss_items


_XML = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Demo</title>
    <item>
      <title>News A</title>
      <link>https://example.com/a</link>
      <pubDate>Mon, 01 Jun 2026 00:00:00 GMT</pubDate>
    </item>
    <item>
      <title>News B</title>
      <link>https://example.com/b</link>
      <pubDate>Mon, 01 Jun 2026 01:00:00 GMT</pubDate>
    </item>
  </channel>
</rss>
"""


@pytest.mark.unit
class TestRssNormal:
    def test_parses_items(self) -> None:
        items = parse_rss_items(_XML, limit=10)
        assert len(items) == 2
        assert items[0]["title"] == "News A"


@pytest.mark.unit
class TestRssBoundary:
    def test_limit_one(self) -> None:
        items = parse_rss_items(_XML, limit=1)
        assert len(items) == 1


@pytest.mark.unit
class TestRssAbnormal:
    def test_limit_zero_empty(self) -> None:
        assert parse_rss_items(_XML, limit=0) == []


@pytest.mark.unit
class TestRssExceptional:
    def test_invalid_xml_raises(self) -> None:
        with pytest.raises(Exception):
            parse_rss_items("<rss>", limit=1)


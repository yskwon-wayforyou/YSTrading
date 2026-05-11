from __future__ import annotations

import io
import zipfile
from pathlib import Path

from gui_desktop.dart_client import DartCorp, parse_corp_code_zip, parse_disclosure_items, save_corp_cache
from gui_desktop.news_client import parse_google_news_rss
from gui_desktop.symbol_master import search_symbols


def _corp_zip() -> bytes:
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<result>
  <list>
    <corp_code>00126380</corp_code>
    <corp_name>삼성전자</corp_name>
    <stock_code>005930</stock_code>
    <modify_date>20240101</modify_date>
  </list>
  <list>
    <corp_code>00258801</corp_code>
    <corp_name>카카오</corp_name>
    <stock_code>035720</stock_code>
    <modify_date>20240101</modify_date>
  </list>
</result>
"""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("CORPCODE.xml", xml)
    return buf.getvalue()


def test_parse_dart_corp_code_zip() -> None:
    rows = parse_corp_code_zip(_corp_zip())

    assert rows[0].corp_name == "삼성전자"
    assert rows[0].stock_code == "005930"
    assert rows[1].corp_code == "00258801"


def test_symbol_search_uses_dart_cache(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    save_corp_cache(
        [
            DartCorp(corp_code="00126380", corp_name="삼성전자", stock_code="005930"),
            DartCorp(corp_code="00258801", corp_name="카카오", stock_code="035720"),
        ],
    )

    hits = search_symbols("카카")

    assert hits
    assert hits[0].code == "035720"
    assert hits[0].name == "카카오"


def test_parse_dart_disclosure_items() -> None:
    rows = parse_disclosure_items(
        {
            "status": "000",
            "list": [
                {
                    "corp_name": "삼성전자",
                    "report_nm": "분기보고서",
                    "rcept_no": "20240501000001",
                    "rcept_dt": "20240501",
                    "flr_nm": "삼성전자",
                },
            ],
        },
    )

    assert rows[0].report_name == "분기보고서"
    assert rows[0].url.endswith("20240501000001")


def test_parse_google_news_rss() -> None:
    rss = """<?xml version="1.0" encoding="UTF-8"?>
<rss><channel><item>
  <title>삼성전자 실적 뉴스</title>
  <link>https://example.com/news</link>
  <pubDate>Mon, 01 May 2024 01:02:03 GMT</pubDate>
  <source>예시뉴스</source>
</item></channel></rss>
"""

    rows = parse_google_news_rss(rss)

    assert rows[0].title == "삼성전자 실적 뉴스"
    assert rows[0].source == "예시뉴스"
    assert rows[0].published == "2024-05-01 01:02"


def test_user_facing_terms_removed_from_major_surfaces() -> None:
    root = Path(__file__).resolve().parents[2]
    surfaces = [
        root / "packages/gui_desktop/main_shell.py",
        root / "packages/gui_desktop/trading_quick_panel.py",
        root / "packages/gui_desktop/news_disclosure_placeholder.py",
        root / "packages/ast_mobile/static/index.html",
    ]
    text = "\n".join(p.read_text(encoding="utf-8") for p in surfaces)
    for forbidden in ("앱 비밀번호", "활동기록", "시세 조회 (REST)", "Tier_C", "추세 구간(시연)"):
        assert forbidden not in text


def test_real_smoke_script_has_explicit_safety_flags() -> None:
    root = Path(__file__).resolve().parents[2]
    text = (root / "scripts" / "real_paper_smoke.py").read_text(encoding="utf-8")

    assert "AST_REAL_API" in text
    assert "AST_REAL_PLACE_ORDER" in text
    assert "ProfileKind.PAPER" in text

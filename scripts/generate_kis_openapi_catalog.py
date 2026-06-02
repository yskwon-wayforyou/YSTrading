#!/usr/bin/env python3
"""Generate KIS OpenAPI catalog from koreainvestment/open-trading-api examples_llm.

Outputs:
  resources/kis_openapi_catalog.json
  docs/operations/kis-catalog/*.md
  docs/operations/OPS-006-kis-openapi-catalog.md (index)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO = "koreainvestment/open-trading-api"
BRANCH = "main"
CATEGORIES = (
    "auth",
    "domestic_stock",
    "domestic_bond",
    "domestic_futureoption",
    "overseas_stock",
    "overseas_futureoption",
    "elw",
    "etfetn",
)

# App implementation map: (category, api_id) -> metadata
IMPLEMENTED: dict[tuple[str, str], dict[str, str]] = {
    ("auth", "auth_token"): {
        "path": "/oauth2/tokenP",
        "method": "POST",
        "screen": "자동(연결 확인)",
        "code": "packages/kis_core/auth.py",
    },
    ("domestic_stock", "inquire_balance"): {
        "path": "/uapi/domestic-stock/v1/trading/inquire-balance",
        "method": "GET",
        "tr_paper": "VTTC8434R",
        "tr_live": "TTTC8434R",
        "screen": "현황 · 잔고",
        "code": "packages/kis_core/domestic/balance.py",
    },
    ("domestic_stock", "inquire_price"): {
        "path": "/uapi/domestic-stock/v1/quotations/inquire-price",
        "method": "GET",
        "tr_id": "FHKST01010100",
        "screen": "종목 조회",
        "code": "packages/kis_core/domestic/quote_rest.py",
    },
    ("domestic_stock", "order_cash"): {
        "path": "/uapi/domestic-stock/v1/trading/order-cash",
        "method": "POST",
        "tr_paper_buy": "VTTC0802U",
        "tr_paper_sell": "VTTC0801U",
        "tr_live_buy": "TTTC0802U",
        "tr_live_sell": "TTTC0801U",
        "screen": "매매·주문",
        "code": "packages/kis_core/services/orders.py",
    },
}

# Folder name in official repo may differ from our key
IMPLEMENTED_ALIASES: dict[tuple[str, str], tuple[str, str]] = {
    ("domestic_stock", "inquire_daily_ccld"): ("domestic_stock", "inquire_daily_ccld"),
}

# daily ccld - check official name
OFFICIAL_DAILY_CCLD = "inquire_daily_ccld"
IMPLEMENTED[("domestic_stock", OFFICIAL_DAILY_CCLD)] = {
    "path": "/uapi/domestic-stock/v1/trading/inquire-daily-ccld",
    "method": "GET",
    "tr_paper": "VTTC8001R",
    "tr_live": "TTTC8001R",
    "screen": "주문 조회",
    "code": "packages/kis_core/domestic/daily_ccld.py",
}

MENU_STUB: dict[str, str] = {
    "asking_price": "종목 조회(호가·예정)",
    "inquire_asking_price": "종목 조회(호가)",
    "inquire_daily_itemchartprice": "종목 조회(차트·예정)",
    "inquire_time_itemchartprice": "종목 조회(분봉·예정)",
    "order_rvsecncl": "매매·주문(정정·예정)",
    "order_cancel": "매매·주문(취소·예정)",
}


def _gh_api(path: str) -> list[dict]:
    url = f"https://api.github.com/repos/{REPO}/contents/{path}?ref={BRANCH}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _raw_py(category: str, api_id: str) -> str:
    path = f"examples_llm/{category}/{api_id}/{api_id}.py"
    url = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{path}"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError:
        return ""


def _parse_meta(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    m = re.search(r"API_URL\s*=\s*[\"']([^\"']+)[\"']", text)
    if m:
        out["path"] = m.group(1)
    m = re.search(r"#\s*\[([^\]]+)\]\s*>\s*([^\[]+)", text)
    if m:
        out["title_ko"] = (m.group(1) + " > " + m.group(2)).strip()
    return out


def _screen_for(api_id: str, impl: dict[str, str] | None) -> str:
    if impl and impl.get("screen"):
        return impl["screen"]
    for prefix, scr in MENU_STUB.items():
        if api_id.startswith(prefix) or api_id == prefix:
            return scr
    if "order" in api_id:
        return "KIS 기능 허브(주문·예정)"
    if "inquire" in api_id or "price" in api_id or "ccnl" in api_id:
        return "KIS 기능 허브(시세·예정)"
    if "balance" in api_id or "account" in api_id:
        return "KIS 기능 허브(잔고·예정)"
    return "KIS 기능 허브"


def _status_for(category: str, api_id: str, impl: dict | None) -> str:
    if impl:
        return "implemented"
    if api_id in MENU_STUB or any(api_id.startswith(p) for p in MENU_STUB):
        return "menu_stub"
    return "catalog_only"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--enrich",
        action="store_true",
        help="Fetch each official .py for API_URL and Korean title (slower)",
    )
    args = ap.parse_args()

    root = Path(__file__).resolve().parents[1]
    out_json = root / "resources" / "kis_openapi_catalog.json"
    cat_dir = root / "docs" / "operations" / "kis-catalog"
    cat_dir.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    catalog: dict[str, object] = {
        "source": f"https://github.com/{REPO}/tree/{BRANCH}/examples_llm",
        "generated_by": "scripts/generate_kis_openapi_catalog.py",
        "categories": {},
    }

    total = 0
    impl_count = 0

    for cat in CATEGORIES:
        entries: list[dict] = []
        try:
            items = _gh_api(f"examples_llm/{cat}")
        except Exception as exc:
            print(f"warn: {cat}: {exc}", file=sys.stderr)
            catalog["categories"][cat] = {"error": str(exc), "apis": []}
            continue
        api_dirs = sorted(x["name"] for x in items if x.get("type") == "dir")

        meta_by_id: dict[str, dict[str, str]] = {}
        if args.enrich:
            with ThreadPoolExecutor(max_workers=10) as pool:
                futs = {pool.submit(_raw_py, cat, aid): aid for aid in api_dirs}
                for fut in as_completed(futs):
                    aid = futs[fut]
                    try:
                        meta_by_id[aid] = _parse_meta(fut.result())
                    except Exception:
                        meta_by_id[aid] = {}
                    time.sleep(0.05)

        for api_id in api_dirs:
            total += 1
            impl = IMPLEMENTED.get((cat, api_id))
            parsed = dict(meta_by_id.get(api_id, {}))
            if impl:
                impl_count += 1
                parsed.update({k: v for k, v in impl.items() if k not in parsed})
            status = _status_for(cat, api_id, impl)
            row = {
                "api_id": api_id,
                "category": cat,
                "status": status,
                "screen": _screen_for(api_id, impl),
                "method": parsed.get("method", impl.get("method") if impl else ""),
                "path": parsed.get("path", impl.get("path") if impl else ""),
                "title_ko": parsed.get("title_ko", ""),
                "official_url": (
                    f"https://github.com/{REPO}/tree/{BRANCH}/examples_llm/{cat}/{api_id}"
                ),
            }
            if impl:
                row["code"] = impl.get("code", "")
            entries.append(row)
        catalog["categories"][cat] = {"count": len(entries), "apis": entries}

        # per-category markdown
        lines = [
            f"# KIS OpenAPI — `{cat}`",
            "",
            f"출처: [open-trading-api/examples_llm/{cat}](https://github.com/{REPO}/tree/{BRANCH}/examples_llm/{cat})",
            "",
            "| API ID | 상태 | 앱 화면 | Method | Path | 한글 설명 |",
            "|--------|------|---------|--------|------|-----------|",
        ]
        for r in entries:
            st = r["status"]
            st_ko = {"implemented": "구현됨", "menu_stub": "허브·스텁", "catalog_only": "카탈로그만"}[st]
            title = (r.get("title_ko") or "").replace("|", "/")[:80]
            path = (r.get("path") or "—").replace("|", "/")
            lines.append(
                f"| `{r['api_id']}` | {st_ko} | {r['screen']} | {r.get('method') or '—'} | `{path}` | {title or '—'} |",
            )
        (cat_dir / f"{cat}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    catalog["summary"] = {"total_apis": total, "implemented_in_app": impl_count}
    out_json.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    index = root / "docs" / "operations" / "OPS-006-kis-openapi-catalog.md"
    idx_lines = [
        "---",
        "title: OPS-006 KIS OpenAPI 카탈로그 (완성본)",
        "trace_id: OPS-006",
        "status: active",
        "---",
        "",
        "## 요약",
        "",
        f"- **총 API 수(공식 샘플 `examples_llm` 기준)**: {total}",
        f"- **앱 REST 구현 완료**: {impl_count} (토큰·잔고·현재가·현금주문·당일체결)",
        f"- **재생성**: `python3 scripts/generate_kis_openapi_catalog.py`",
        f"- **머신 readable JSON**: `resources/kis_openapi_catalog.json`",
        "",
        "## 카테고리별 전체 목록",
        "",
    ]
    for cat in CATEGORIES:
        n = catalog["categories"].get(cat, {}).get("count", 0)
        idx_lines.append(f"- [{cat} ({n})](./kis-catalog/{cat}.md)")
    idx_lines.extend(
        [
            "",
            "## 앱 화면 ↔ API 매핑",
            "",
            "| 화면(탭/메뉴) | 연결 API (구현됨) |",
            "|---------------|-------------------|",
            "| 현황 · 잔고 | `inquire_balance` |",
            "| 종목 조회 | `inquire_price` |",
            "| 매매·주문 | `order_cash` |",
            "| 주문 조회 | `inquire_daily_ccld` |",
            "| KIS 기능 허브 | 전체 카탈로그 탐색 + 미구현 API 스텁·문서 링크 |",
            "| 증권사 연결 확인 | `auth_token` |",
            "",
            "UI 콘티: [UI-007-kis-api-hub-storyboard.md](../ui/UI-007-kis-api-hub-storyboard.md)",
            "",
            "## 계좌 식별 (KIS REST 아님)",
            "",
            "- `packages/kis_core/domestic/accounts.py` — secrets/gui_settings 기반 계좌 목록",
            "- `packages/gui_desktop/account_selector.py` — 콤보박스 UX",
            "",
            "## 확장 절차",
            "",
            "1. `tr_registry.py`에 path·TR_ID 등록",
            "2. `kis_core/domestic/*.py` wrapper",
            "3. `kis_api_hub_panel` 또는 해당 기능 탭 연동",
            "4. respx 단위 테스트 + GUI/시나리오",
            "",
        ],
    )
    index.write_text("\n".join(idx_lines), encoding="utf-8")
    print(f"wrote {out_json} ({total} apis, {impl_count} implemented)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

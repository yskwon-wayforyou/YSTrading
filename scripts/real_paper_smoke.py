#!/usr/bin/env python3
"""저장된 모의투자 계좌로 실제 기능을 점검하고 리포트를 남긴다.

실제 외부 API를 호출하므로 ``AST_REAL_API=1`` 일 때만 동작한다. 모의 주문은 추가로
``AST_REAL_PLACE_ORDER=1`` 이 있어야 실행된다.
"""
# ruff: noqa: E402

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "packages"
if str(PKG) not in sys.path:
    sys.path.insert(0, str(PKG))

from gui_desktop.balance_summary import extract_quote_int
from gui_desktop.dart_client import ensure_corp_codes, fetch_disclosures, find_corp_by_stock_code
from gui_desktop.gui_settings import load_gui_settings
from gui_desktop.news_client import fetch_stock_news
from gui_desktop.symbol_resolve import resolve_domestic_symbol_user_input, symbol_display_label
from kis_core.client import KisHttpClient
from kis_core.config import DEFAULT_KIS_PAPER_BASE_URL_STR, KisProfile, ProfileKind
from kis_core.domestic.balance import inquire_integrated_balance
from kis_core.domestic.daily_ccld import inquire_daily_order_conclusion
from kis_core.domestic.quote_rest import inquire_price_snapshot
from kis_core.domestic.tr_registry import cash_limit_tr_pair
from kis_core.kis_vault import load_kis_vault, profile_credentials
from kis_core.services.order import OrderSide, StockOrderIntent
from kis_core.services.orders import OrderService


@dataclass
class StepResult:
    name: str
    status: str
    detail: str = ""
    data: dict[str, Any] | None = None


def _load_user_env() -> None:
    from kis_core.user_paths import user_data_root

    for path in (user_data_root() / ".env", ROOT / ".env"):
        if not path.is_file():
            continue
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v


def _mask_account(cano: str) -> str:
    s = cano.strip()
    if len(s) <= 4:
        return "*" * len(s)
    return s[:2] + "*" * (len(s) - 4) + s[-2:]


def _write_report(report: dict[str, Any], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "real_smoke_report.json"
    md_path = out_dir / "real_smoke_report.md"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# 실제 모의투자 기능 검증 리포트", "", f"- 생성 시각: {report['created_at']}", ""]
    for step in report["steps"]:
        lines.append(f"- {step['name']}: {step['status']} — {step.get('detail', '')}")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _step(name: str, fn: Callable[[], dict[str, Any]]) -> StepResult:
    try:
        data = fn()
        return StepResult(name=name, status=data.pop("status", "동작함"), detail=str(data.pop("detail", "")), data=data)
    except Exception as exc:
        return StepResult(name=name, status="API 오류", detail=str(exc))


async def _kis_flow(
    *,
    prof: KisProfile,
    cano: str,
    prdt: str,
    symbol: str,
    place_order: bool,
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    async with KisHttpClient(prof) as cli:
        await cli._tokens.get_access_token()
        out["token"] = {"status": "동작함", "detail": "access token 발급 성공"}
        bal = await inquire_integrated_balance(cli, cano=cano, acnt_prdt_cd=prdt)
        out["balance"] = {"status": "동작함", "detail": "잔고 조회 성공", "preview": str(bal)[:1000]}
        quote = await inquire_price_snapshot(cli, symbol=symbol)
        quote_output = quote.get("output") if isinstance(quote.get("output"), dict) else quote
        price = extract_quote_int(quote_output, "stck_prpr", "STCK_PRPR")
        out["quote"] = {"status": "동작함", "detail": f"{symbol_display_label(symbol)} 시세 조회 성공", "price": price}
        if place_order:
            if prof.kind != ProfileKind.PAPER:
                out["order"] = {"status": "구현 미흡", "detail": "실전 계정 주문은 스모크 테스트에서 차단됨"}
            elif price <= 0:
                out["order"] = {"status": "API 오류", "detail": "현재가를 읽지 못해 모의 주문을 실행하지 않음"}
            else:
                tr_buy, tr_sell = cash_limit_tr_pair(prof.kind)
                svc = OrderService(client=cli)
                reply = await svc.place_cash_limit(
                    StockOrderIntent(symbol=symbol, quantity=1, limit_price=price),
                    OrderSide.BUY,
                    tr_buy=tr_buy,
                    tr_sell=tr_sell,
                    cano=cano,
                    acnt_prdt_cd=prdt,
                )
                out["order"] = {
                    "status": "동작함",
                    "detail": "1주 모의 매수 주문 응답 수신",
                    "preview": str(reply)[:1000],
                }
        else:
            out["order"] = {"status": "구현 미흡", "detail": "AST_REAL_PLACE_ORDER=1 이 없어 주문 실행은 건너뜀"}
        today = time.strftime("%Y%m%d")
        ccld = await inquire_daily_order_conclusion(cli, cano=cano, acnt_prdt_cd=prdt, start_date=today, end_date=today)
        out["ccld"] = {"status": "동작함", "detail": "당일 주문·체결 조회 성공", "preview": str(ccld)[:1000]}
    return out


async def _kis_token_quote_flow(*, prof: KisProfile, symbol: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    async with KisHttpClient(prof) as cli:
        await cli._tokens.get_access_token()
        out["token"] = {"status": "동작함", "detail": "access token 발급 성공"}
        quote = await inquire_price_snapshot(cli, symbol=symbol)
        quote_output = quote.get("output") if isinstance(quote.get("output"), dict) else quote
        price = extract_quote_int(quote_output, "stck_prpr", "STCK_PRPR")
        out["quote"] = {"status": "동작함", "detail": f"{symbol_display_label(symbol)} 시세 조회 성공", "price": price}
    return out


def run(out_dir: Path) -> dict[str, Any]:
    _load_user_env()
    if os.environ.get("AST_REAL_API") != "1":
        raise RuntimeError("AST_REAL_API=1 이 설정되어야 실제 모의투자 검증을 실행합니다.")

    gs = load_gui_settings()
    cano = gs.account_cano.strip()
    prdt = (gs.account_acnt_prdt_cd or "01").strip()
    account_ok = len(cano) == 8 and cano.isdigit() and len(prdt) == 2 and prdt.isdigit()

    creds = profile_credentials(load_kis_vault(), kind=ProfileKind.PAPER.value)
    prof = KisProfile(
        kind=ProfileKind.PAPER,
        base_url=creds.get("base_url") or DEFAULT_KIS_PAPER_BASE_URL_STR,
        app_key=creds["app_key"],
        app_secret=creds["app_secret"],
    )
    prof.validate_host_alignment(relaxed=False)

    steps: list[StepResult] = []
    code, err = resolve_domestic_symbol_user_input(os.environ.get("AST_REAL_SYMBOL", "삼성전자"))
    if err or not code:
        raise RuntimeError(err or "검증 종목을 찾지 못했습니다.")
    steps.append(StepResult("종목명 검색", "동작함", f"{symbol_display_label(code)}"))

    if account_ok:
        kis = asyncio.run(
            _kis_flow(
                prof=prof,
                cano=cano,
                prdt=prdt,
                symbol=code,
                place_order=os.environ.get("AST_REAL_PLACE_ORDER") == "1",
            ),
        )
        for key, label in (
            ("token", "증권사 연결"),
            ("balance", "잔고 조회"),
            ("quote", "시세 조회"),
            ("order", "모의 주문"),
            ("ccld", "주문·체결 조회"),
        ):
            item = kis.get(key, {})
            steps.append(
                StepResult(label, str(item.get("status", "API 오류")), str(item.get("detail", "")), dict(item)),
            )
    else:
        kis = asyncio.run(_kis_token_quote_flow(prof=prof, symbol=code))
        for key, label in (("token", "증권사 연결"), ("quote", "시세 조회")):
            item = kis.get(key, {})
            steps.append(
                StepResult(label, str(item.get("status", "API 오류")), str(item.get("detail", "")), dict(item)),
            )
        detail = "저장된 계좌번호가 8자리 숫자가 아니어서 계좌 API는 실행하지 않음"
        steps.append(StepResult("잔고 조회", "계정 조건 오류", detail))
        steps.append(StepResult("모의 주문", "계정 조건 오류", detail))
        steps.append(StepResult("주문·체결 조회", "계정 조건 오류", detail))

    def _dart_step() -> dict[str, Any]:
        ensure_corp_codes(refresh=False)
        corp = find_corp_by_stock_code(code)
        if corp is None:
            ensure_corp_codes(refresh=True)
            corp = find_corp_by_stock_code(code)
        if corp is None:
            return {"status": "구현 미흡", "detail": "대상 종목의 DART 회사코드를 찾지 못함"}
        rows = fetch_disclosures(corp_code=corp.corp_code)
        return {"count": len(rows), "detail": "최근 공시 조회 성공"}

    steps.append(
        _step(
            "DART 공시",
            _dart_step,
        ),
    )
    steps.append(
        _step(
            "뉴스 조회",
            lambda: {
                "count": len(fetch_stock_news(symbol_display_label(code))),
                "detail": "종목 뉴스 조회 성공",
            },
        ),
    )

    report = {
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "profile_kind": ProfileKind.PAPER.value,
        "account": _mask_account(cano) if cano else "",
        "acnt_prdt_cd": prdt,
        "symbol": symbol_display_label(code),
        "steps": [asdict(x) for x in steps],
    }
    _write_report(report, out_dir)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=str(ROOT / "artifacts"), help="리포트를 저장할 폴더")
    args = parser.parse_args(argv)
    try:
        report = run(Path(args.out_dir))
    except Exception as exc:
        print(f"실제 검증 실패: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

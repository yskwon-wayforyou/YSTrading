from __future__ import annotations

import asyncio
import json
import os
import threading
import traceback
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse
from uuid import UUID

from ast_mobile.balance_summary import summarize_balance_for_ui
from ast_mobile.mobile_settings import (
    load_gui_settings,
    persist_account_fields,
    resolve_default_account_from_secrets,
    save_startup_profile_kind,
)
from event_store.sqlite_store import EventStore
from gui_desktop.dart_client import (
    ensure_corp_codes,
    fetch_disclosures,
    find_corp_by_stock_code,
    resolve_dart_api_key,
)
from gui_desktop.news_client import fetch_stock_news
from gui_desktop.symbol_master import search_symbols
from gui_desktop.symbol_resolve import resolve_domestic_symbol_user_input, symbol_display_label
from kis_core.client import KisHttpClient
from kis_core.config import (
    DEFAULT_KIS_LIVE_BASE_URL_STR,
    DEFAULT_KIS_PAPER_BASE_URL_STR,
    KisProfile,
    ProfileKind,
)
from kis_core.domestic.balance import inquire_integrated_balance
from kis_core.domestic.daily_ccld import inquire_daily_order_conclusion
from kis_core.domestic.quote_rest import inquire_price_snapshot
from kis_core.domestic.tr_registry import ORDER_CASH_PATH, cash_limit_tr_pair
from kis_core.errors import ProfileMismatchError
from kis_core.errors import ValidationError as KISValidationError
from kis_core.kis_vault import (
    KisVaultError,
    deep_merge_vault,
    load_kis_vault,
    profile_credentials,
    resolve_vault_path,
    user_kis_vault_path,
    write_kis_vault,
)
from kis_core.services.order import OrderSide, StockOrderIntent
from kis_core.services.orders import OrderService

LISTEN_HOST = "127.0.0.1"
LISTEN_PORT = 8765

_server_lock = threading.Lock()
_server: ThreadingHTTPServer | None = None
_state_lock = threading.Lock()

_state: dict[str, Any] = {
    "profile_kind": ProfileKind.PAPER.value,
    "paper_base_url": "",
    "paper_app_key": "",
    "paper_app_secret": "",
    "live_base_url": "",
    "live_app_key": "",
    "live_app_secret": "",
    "cano": "",
    "acnt_prdt": "01",
}
_store: EventStore | None = None

from ast_mobile.hub_api import HubState  # noqa: E402
from ast_mobile.hub_auth import SessionTokenStore  # noqa: E402

_hub = HubState()
_tokens = SessionTokenStore()


def _data_dir() -> Path:
    from kis_core.user_paths import user_data_root

    return user_data_root()


def _event_store() -> EventStore:
    global _store
    if _store is None:
        _data_dir().mkdir(parents=True, exist_ok=True)
        _store = EventStore(_data_dir() / "events.sqlite3")
    return _store


def _audit(profile: str, event_type: str, payload: dict[str, Any]) -> None:
    _event_store().append(profile=profile, event_type=event_type, payload=payload)


def _sync_state_from_disk() -> None:
    gs = load_gui_settings()
    fallback = resolve_default_account_from_secrets(profile_kind=gs.startup_profile_kind)
    with _state_lock:
        _state["profile_kind"] = gs.startup_profile_kind
        _state["cano"] = gs.account_cano or (fallback[0] if fallback else "")
        _state["acnt_prdt"] = gs.account_acnt_prdt_cd or (fallback[1] if fallback else "01") or "01"


def _build_profile_model() -> KisProfile:
    with _state_lock:
        pk = _state["profile_kind"]
        kind = ProfileKind(pk)
        if kind == ProfileKind.PAPER:
            raw_url, ak, sec = (
                _state["paper_base_url"],
                _state["paper_app_key"],
                _state["paper_app_secret"],
            )
        else:
            raw_url, ak, sec = (
                _state["live_base_url"],
                _state["live_app_key"],
                _state["live_app_secret"],
            )
        raw = (raw_url or "").strip()
        if not raw:
            raw = DEFAULT_KIS_LIVE_BASE_URL_STR if kind == ProfileKind.LIVE else DEFAULT_KIS_PAPER_BASE_URL_STR
        return KisProfile(
            kind=kind,
            base_url=raw,
            app_key=(ak or "").strip() or "_",
            app_secret=(sec or "").strip() or "_",
        )


def _run_async(coro: Any) -> Any:
    return asyncio.run(coro)


def _load_vault_into_state(*, path: Path | None = None) -> None:
    p = path
    if p is None:
        p = resolve_vault_path()
    if p is None or not p.is_file():
        return
    if not os.environ.get("AST_KIS_VAULT_KEY", "").strip():
        return
    vault = load_kis_vault(p)
    with _state_lock:
        for kind in (ProfileKind.PAPER.value, ProfileKind.LIVE.value):
            cred = profile_credentials(vault, kind=kind)
            bu = cred.get("base_url", "")
            if kind == ProfileKind.PAPER.value:
                _state["paper_app_key"] = cred["app_key"]
                _state["paper_app_secret"] = cred["app_secret"]
                _state["paper_base_url"] = bu if isinstance(bu, str) else ""
            else:
                _state["live_app_key"] = cred["app_key"]
                _state["live_app_secret"] = cred["app_secret"]
                _state["live_base_url"] = bu if isinstance(bu, str) else ""


def ensure_server_running() -> None:
    global _server
    with _server_lock:
        if _server is not None:
            return
        _sync_state_from_disk()
        try:
            _load_vault_into_state()
        except KisVaultError:
            pass

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format: str, *args: Any) -> None:
                return

            def _read_json(self) -> dict[str, Any]:
                n = int(self.headers.get("Content-Length") or 0)
                if n <= 0:
                    return {}
                raw = self.rfile.read(n)
                try:
                    out = json.loads(raw.decode("utf-8"))
                except json.JSONDecodeError:
                    return {}
                return out if isinstance(out, dict) else {}

            def _send_json(self, obj: dict[str, Any], status: int = HTTPStatus.OK) -> None:
                body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _send_html(self, html: bytes) -> None:
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.end_headers()
                self.wfile.write(html)

            def do_GET(self) -> None:  # noqa: N802
                u = urlparse(self.path)
                if u.path in ("", "/"):
                    p = Path(__file__).resolve().parent / "static" / "index.html"
                    self._send_html(p.read_bytes())
                    return
                if u.path == "/api/status":
                    with _state_lock:
                        st = {
                            "ok": True,
                            "profile_kind": _state["profile_kind"],
                            "vault_path": str(user_kis_vault_path()),
                            "vault_resolved": str(resolve_vault_path() or ""),
                            "fernet_configured": bool(os.environ.get("AST_KIS_VAULT_KEY", "").strip()),
                            "cano": _state["cano"],
                            "acnt_prdt": _state["acnt_prdt"],
                        }
                    self._send_json(st)
                    return
                if u.path == "/api/settings":
                    gs = load_gui_settings()
                    with _state_lock:
                        self._send_json(
                            {
                                "ok": True,
                                "gui": {
                                    "startup_profile_kind": gs.startup_profile_kind,
                                    "account_cano": gs.account_cano,
                                    "account_acnt_prdt_cd": gs.account_acnt_prdt_cd,
                                },
                                "session": {
                                    "profile_kind": _state["profile_kind"],
                                    "paper_base_url": _state["paper_base_url"],
                                    "live_base_url": _state["live_base_url"],
                                    "cano": _state["cano"],
                                    "acnt_prdt": _state["acnt_prdt"],
                                    "paper_key_set": bool(_state["paper_app_key"].strip()),
                                    "live_key_set": bool(_state["live_app_key"].strip()),
                                },
                            },
                        )
                    return
                if u.path == "/healthz":
                    self._send_json({"ok": True, "service": "ast_mobile"})
                    return
                if u.path.startswith("/nl/intent/"):
                    iid = u.path.rsplit("/", 1)[-1]
                    intent = _hub.nl.get_intent(UUID(iid))
                    if intent is None:
                        self._send_json({"ok": False, "error": "not found"}, HTTPStatus.NOT_FOUND)
                        return
                    self._send_json(
                        {
                            "ok": True,
                            "intent": {
                                "intent_id": str(intent.intent_id),
                                "symbol": intent.symbol,
                                "side": intent.side,
                                "qty": intent.qty,
                            },
                        },
                    )
                    return
                if u.path == "/api/approvals":
                    tok = self.headers.get("X-Session-Token")
                    if not _tokens.validate(tok):
                        self._send_json({"ok": False, "error": "unauthorized"}, HTTPStatus.UNAUTHORIZED)
                        return
                    self._send_json({"ok": True, "pending": _hub.list_approvals()})
                    return
                if u.path == "/api/events":
                    lim_s = parse_qs(u.query).get("limit", ["80"])[0]
                    try:
                        lim = max(1, min(500, int(lim_s)))
                    except ValueError:
                        lim = 80
                    rows = _event_store().recent(lim)
                    self._send_json(
                        {
                            "ok": True,
                            "events": [
                                {
                                    "ts_utc": e.ts_utc,
                                    "profile": e.profile,
                                    "event_type": e.event_type,
                                    "payload": e.payload,
                                }
                                for e in rows
                            ],
                        },
                    )
                    return
                self._send_json({"ok": False, "error": "not found"}, HTTPStatus.NOT_FOUND)

            def do_POST(self) -> None:  # noqa: N802
                u = urlparse(self.path)
                body = self._read_json()
                try:
                    if u.path == "/api/config":
                        self._handle_config(body)
                    elif u.path == "/api/ping":
                        self._handle_ping()
                    elif u.path == "/api/balance":
                        self._handle_balance()
                    elif u.path == "/api/quote":
                        self._handle_quote(body)
                    elif u.path == "/api/symbols":
                        self._handle_symbols(body)
                    elif u.path == "/api/news":
                        self._handle_news(body)
                    elif u.path == "/api/dart":
                        self._handle_dart(body)
                    elif u.path == "/api/order":
                        self._handle_order(body)
                    elif u.path == "/api/ccld":
                        self._handle_ccld(body)
                    elif u.path == "/api/vault/save":
                        self._handle_vault_save(body)
                    elif u.path == "/api/vault/load":
                        self._handle_vault_load()
                    elif u.path == "/api/fernet/generate":
                        self._handle_fernet_gen()
                    elif u.path == "/api/events/export":
                        self._handle_events_export()
                    elif u.path == "/api/ml/train_demo":
                        self._send_json(
                            {
                                "ok": False,
                                "error": "Android에는 ML 학습 스택을 포함하지 않습니다. 데스크톱 빌드를 사용하세요.",
                            },
                            HTTPStatus.NOT_IMPLEMENTED,
                        )
                    elif u.path == "/api/addons/reload":
                        self._send_json(
                            {"ok": False, "error": "애드온 리로드는 데스크톱 전용입니다."},
                            HTTPStatus.NOT_IMPLEMENTED,
                        )
                    elif u.path == "/api/hub/pair":
                        token = _tokens.issue()
                        self._send_json({"ok": True, "session_token": token})
                    elif u.path == "/nl/parse":
                        self._send_json({"ok": True, **_hub.nl_parse(body)})
                    elif u.path == "/nl/confirm":
                        self._send_json({"ok": True, **_hub.nl_confirm(body)})
                    elif u.path == "/api/approvals/approve":
                        tok = self.headers.get("X-Session-Token")
                        if not _tokens.validate(tok):
                            self._send_json({"ok": False, "error": "unauthorized"}, HTTPStatus.UNAUTHORIZED)
                            return
                        rid = body.get("request_id")
                        if not rid:
                            self._send_json({"ok": False, "error": "request_id required"}, HTTPStatus.BAD_REQUEST)
                            return
                        from uuid import UUID

                        _hub.approval_gate.approve(UUID(str(rid)), channel=str(body.get("channel", "android")))
                        self._send_json({"ok": True})
                    elif u.path == "/api/quote/push":
                        sym = str(body.get("symbol", ""))
                        delta = _hub.push_quote_delta(sym, body)
                        self._send_json({"ok": True, "delta": delta})
                    else:
                        self._send_json({"ok": False, "error": "not found"}, HTTPStatus.NOT_FOUND)
                except Exception as exc:
                    tb = traceback.format_exc()
                    self._send_json(
                        {"ok": False, "error": str(exc), "trace": tb[-4000:]},
                        HTTPStatus.INTERNAL_SERVER_ERROR,
                    )

            def _handle_config(self, body: dict[str, Any]) -> None:
                vk = body.get("vault_key")
                if isinstance(vk, str) and vk.strip():
                    os.environ["AST_KIS_VAULT_KEY"] = vk.strip()
                    from kis_core.user_paths import user_data_root

                    fk = user_data_root() / ".fernet_key_env"
                    fk.parent.mkdir(parents=True, exist_ok=True)
                    fk.write_text(vk.strip(), encoding="utf-8")
                pk = body.get("profile_kind")
                with _state_lock:
                    if isinstance(pk, str) and pk in (ProfileKind.PAPER.value, ProfileKind.LIVE.value):
                        _state["profile_kind"] = pk
                        save_startup_profile_kind(pk)
                    for side in ("paper", "live"):
                        b = body.get(side)
                        if isinstance(b, dict):
                            u = b.get("base_url")
                            k = b.get("app_key")
                            s = b.get("app_secret")
                            if isinstance(u, str):
                                _state[f"{side}_base_url"] = u
                            if isinstance(k, str):
                                _state[f"{side}_app_key"] = k
                            if isinstance(s, str):
                                _state[f"{side}_app_secret"] = s
                    ca = body.get("cano")
                    pr = body.get("acnt_prdt")
                    if isinstance(ca, str):
                        _state["cano"] = ca.strip()
                    if isinstance(pr, str):
                        _state["acnt_prdt"] = pr.strip() or "01"
                    persist_account_fields(cano=_state["cano"], acnt_prdt_cd=_state["acnt_prdt"])
                self._send_json({"ok": True})

            def _handle_ping(self) -> None:
                prof = _build_profile_model()
                prof.validate_host_alignment(relaxed=False)

                async def ping() -> str:
                    async with KisHttpClient(prof) as cli:
                        return await cli._tokens.get_access_token()

                tok = _run_async(ping())
                masked = tok[:6] + "…" if len(tok) > 6 else "…"
                with _state_lock:
                    pk = _state["profile_kind"]
                _audit(pk, "connection_ok", {"token_preview": masked})
                self._send_json({"ok": True, "message": "연결 성공", "token_preview": masked})

            def _handle_balance(self) -> None:
                with _state_lock:
                    cano = _state["cano"].strip()
                    prdt = _state["acnt_prdt"].strip() or "01"
                    pk = _state["profile_kind"]
                if len(cano) != 8 or not cano.isdigit():
                    self._send_json({"ok": False, "error": "8자리 숫자 계좌번호를 입력하세요."}, HTTPStatus.BAD_REQUEST)
                    return
                if len(prdt) != 2 or not prdt.isdigit():
                    self._send_json({"ok": False, "error": "2자리 숫자 상품코드를 입력하세요."}, HTTPStatus.BAD_REQUEST)
                    return
                prof = _build_profile_model()
                prof.validate_host_alignment(relaxed=False)

                async def doit() -> dict[str, Any]:
                    async with KisHttpClient(prof) as cli:
                        return await inquire_integrated_balance(cli, cano=cano, acnt_prdt_cd=prdt)

                out = _run_async(doit())
                kpis, holdings = summarize_balance_for_ui(out)
                _audit(pk, "balance_ok", {"preview": str(out)[:2000]})
                self._send_json({"ok": True, "raw": out, "summary": {"kpis": kpis, "holdings": holdings}})

            def _handle_quote(self, body: dict[str, Any]) -> None:
                raw = str(body.get("symbol", "")).strip()
                sym, err = resolve_domestic_symbol_user_input(raw)
                if not sym:
                    self._send_json(
                        {"ok": False, "error": err or "종목명 또는 6자리 종목코드를 입력하세요."},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return
                prof = _build_profile_model()
                prof.validate_host_alignment(relaxed=False)

                async def doit() -> dict[str, Any]:
                    async with KisHttpClient(prof) as cli:
                        return await inquire_price_snapshot(cli, symbol=sym)

                out = _run_async(doit())
                with _state_lock:
                    pk = _state["profile_kind"]
                _audit(pk, "quote_ok", {"symbol": sym})
                self._send_json({"ok": True, "symbol": sym, "label": symbol_display_label(sym), "data": out})

            def _handle_symbols(self, body: dict[str, Any]) -> None:
                query = str(body.get("query", "")).strip()
                hits = search_symbols(query, limit=20)
                self._send_json(
                    {
                        "ok": True,
                        "symbols": [
                            {
                                "code": h.code,
                                "name": h.name,
                                "label": h.label(),
                                "source": h.source,
                                "corp_code": h.corp_code,
                            }
                            for h in hits
                        ],
                    },
                )

            def _handle_news(self, body: dict[str, Any]) -> None:
                raw = str(body.get("symbol", "")).strip()
                code, err = resolve_domestic_symbol_user_input(raw)
                if not code:
                    self._send_json({"ok": False, "error": err or "종목을 확인하세요."}, HTTPStatus.BAD_REQUEST)
                    return
                rows = fetch_stock_news(symbol_display_label(code))
                with _state_lock:
                    pk = _state["profile_kind"]
                _audit(pk, "news_lookup_ok", {"symbol": code, "count": len(rows)})
                self._send_json(
                    {
                        "ok": True,
                        "symbol": code,
                        "label": symbol_display_label(code),
                        "news": [
                            {"title": x.title, "source": x.source, "published": x.published, "url": x.url} for x in rows
                        ],
                    },
                )

            def _handle_dart(self, body: dict[str, Any]) -> None:
                key = str(body.get("dart_api_key", "")).strip()
                if key:
                    os.environ["DART_CRTFC_KEY"] = key
                if not resolve_dart_api_key():
                    self._send_json(
                        {"ok": False, "error": "DART API 키를 입력하거나 DART_CRTFC_KEY 환경 변수를 설정하세요."},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return
                raw = str(body.get("symbol", "")).strip()
                code, err = resolve_domestic_symbol_user_input(raw)
                if not code:
                    self._send_json({"ok": False, "error": err or "종목을 확인하세요."}, HTTPStatus.BAD_REQUEST)
                    return
                ensure_corp_codes(refresh=bool(body.get("refresh_codes")))
                corp = find_corp_by_stock_code(code)
                if corp is None:
                    ensure_corp_codes(refresh=True)
                    corp = find_corp_by_stock_code(code)
                if corp is None:
                    self._send_json({"ok": False, "error": "DART 회사코드를 찾지 못했습니다."}, HTTPStatus.NOT_FOUND)
                    return
                rows = fetch_disclosures(corp_code=corp.corp_code)
                with _state_lock:
                    pk = _state["profile_kind"]
                _audit(pk, "dart_lookup_ok", {"symbol": code, "corp": corp.corp_name, "count": len(rows)})
                self._send_json(
                    {
                        "ok": True,
                        "symbol": code,
                        "label": symbol_display_label(code),
                        "corp": {"corp_code": corp.corp_code, "corp_name": corp.corp_name},
                        "disclosures": [
                            {
                                "receipt_date": x.receipt_date,
                                "corp_name": x.corp_name,
                                "report_name": x.report_name,
                                "submitter": x.submitter,
                                "url": x.url,
                            }
                            for x in rows
                        ],
                    },
                )

            def _handle_order(self, body: dict[str, Any]) -> None:
                side_s = str(body.get("side", "buy")).lower()
                side = OrderSide.BUY if side_s != "sell" else OrderSide.SELL
                try:
                    prof = _build_profile_model()
                    prof.validate_host_alignment(relaxed=False)
                    intent = StockOrderIntent(
                        symbol=str(body.get("symbol", "")),
                        quantity=int(body.get("quantity", 0)),
                        limit_price=int(body.get("price", 0)),
                    )
                except (ProfileMismatchError, KISValidationError, ValueError) as exc:
                    self._send_json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)
                    return
                confirm = bool(body.get("confirm_live"))
                if prof.kind == ProfileKind.LIVE and not confirm:
                    self._send_json(
                        {"ok": False, "error": "실계좌 주문은 confirm_live=true 가 필요합니다."},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return
                with _state_lock:
                    cano = _state["cano"].strip()
                    prdt = _state["acnt_prdt"].strip() or "01"
                    pk = _state["profile_kind"]
                if len(cano) != 8 or not cano.isdigit():
                    self._send_json({"ok": False, "error": "8자리 계좌번호를 확인하세요."}, HTTPStatus.BAD_REQUEST)
                    return
                if len(prdt) != 2 or not prdt.isdigit():
                    self._send_json({"ok": False, "error": "2자리 상품코드를 확인하세요."}, HTTPStatus.BAD_REQUEST)
                    return
                tr_buy, tr_sell = cash_limit_tr_pair(prof.kind)

                async def doit() -> dict[str, Any]:
                    async with KisHttpClient(prof) as cli:
                        svc = OrderService(client=cli)

                        async def live_ok(_intent: StockOrderIntent, _s: OrderSide) -> bool:
                            return True

                        return await svc.place_cash_limit(
                            intent,
                            side,
                            tr_buy=tr_buy,
                            tr_sell=tr_sell,
                            live_confirm=live_ok if prof.kind == ProfileKind.LIVE else None,
                            cano=cano,
                            acnt_prdt_cd=prdt,
                        )

                try:
                    reply = _run_async(doit())
                    _audit(pk, "order_response", {"path": ORDER_CASH_PATH, "body": reply})
                    self._send_json({"ok": True, "data": reply})
                except Exception as exc:
                    _audit(pk, "order_failed", {"error": str(exc)})
                    self._send_json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)

            def _handle_ccld(self, body: dict[str, Any]) -> None:
                start = str(body.get("start_date", "")).strip()
                end = str(body.get("end_date", "")).strip()
                if len(start) != 8 or len(end) != 8 or not start.isdigit() or not end.isdigit():
                    self._send_json(
                        {"ok": False, "error": "start_date/end_date 는 YYYYMMDD 8자리"},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return
                ccld_dvsn = str(body.get("ccld_dvsn", "00")).strip() or "00"
                with _state_lock:
                    cano = _state["cano"].strip()
                    prdt = _state["acnt_prdt"].strip() or "01"
                    pk = _state["profile_kind"]
                if len(cano) != 8 or not cano.isdigit():
                    self._send_json({"ok": False, "error": "8자리 계좌번호를 확인하세요."}, HTTPStatus.BAD_REQUEST)
                    return
                if len(prdt) != 2 or not prdt.isdigit():
                    self._send_json({"ok": False, "error": "2자리 상품코드를 확인하세요."}, HTTPStatus.BAD_REQUEST)
                    return
                prof = _build_profile_model()
                prof.validate_host_alignment(relaxed=False)

                async def doit() -> dict[str, Any]:
                    async with KisHttpClient(prof) as cli:
                        return await inquire_daily_order_conclusion(
                            cli,
                            cano=cano,
                            acnt_prdt_cd=prdt,
                            start_date=start,
                            end_date=end,
                            ccld_dvsn=ccld_dvsn,
                        )

                out = _run_async(doit())
                _audit(pk, "ccld_ok", {"range": f"{start}-{end}"})
                self._send_json({"ok": True, "data": out})

            def _handle_vault_save(self, body: dict[str, Any]) -> None:
                if not os.environ.get("AST_KIS_VAULT_KEY", "").strip():
                    self._send_json({"ok": False, "error": "먼저 Fernet 보안키를 설정하세요."}, HTTPStatus.BAD_REQUEST)
                    return

                def blk(side: str) -> dict[str, str]:
                    b = body.get(side)
                    if not isinstance(b, dict):
                        return {}
                    pu = str(b.get("base_url", "")).strip()
                    pk_ = str(b.get("app_key", "")).strip()
                    ps = str(b.get("app_secret", "")).strip()
                    out: dict[str, str] = {"app_key": pk_, "app_secret": ps}
                    if pu:
                        out["base_url"] = pu
                    return out

                paper_block = blk("paper")
                live_block = blk("live")
                if len(paper_block.get("app_key", "")) < 2 or len(live_block.get("app_key", "")) < 2:
                    self._send_json(
                        {"ok": False, "error": "paper/live 앱키·시크릿이 모두 필요합니다."},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return
                if "base_url" not in paper_block:
                    paper_block["base_url"] = DEFAULT_KIS_PAPER_BASE_URL_STR
                if "base_url" not in live_block:
                    live_block["base_url"] = DEFAULT_KIS_LIVE_BASE_URL_STR
                uvp = user_kis_vault_path()
                merged: dict[str, Any] = {
                    "schema": 1,
                    ProfileKind.PAPER.value: dict(paper_block),
                    ProfileKind.LIVE.value: dict(live_block),
                }
                if uvp.is_file():
                    old = load_kis_vault(uvp)
                    if isinstance(old, dict):
                        deep_merge_vault(old, merged)
                        merged = old
                        merged.setdefault("schema", 1)
                merged[ProfileKind.PAPER.value] = dict(paper_block)
                merged[ProfileKind.LIVE.value] = dict(live_block)
                write_kis_vault(merged, uvp)
                _load_vault_into_state(path=uvp)
                with _state_lock:
                    pk = _state["profile_kind"]
                _audit(pk, "vault_saved", {"path": str(uvp.resolve())})
                self._send_json({"ok": True, "path": str(uvp)})

            def _handle_vault_load(self) -> None:
                try:
                    _load_vault_into_state()
                except KisVaultError as exc:
                    self._send_json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)
                    return
                self._send_json({"ok": True})

            def _handle_fernet_gen(self) -> None:
                from cryptography.fernet import Fernet

                raw = Fernet.generate_key().decode("ascii")
                self._send_json({"ok": True, "key": raw})

            def _handle_events_export(self) -> None:
                out = _data_dir() / "events_export.jsonl"
                n = _event_store().export_jsonl(out)
                with _state_lock:
                    pk = _state["profile_kind"]
                _audit(pk, "events_exported", {"path": str(out), "rows": n})
                self._send_json({"ok": True, "path": str(out), "rows": n})

        _server = ThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), Handler)
        threading.Thread(target=_server.serve_forever, daemon=True).start()

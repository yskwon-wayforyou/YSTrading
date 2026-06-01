"""앱 재시작 후에도 유지되는 GUI 설정(평문 비밀번호는 저장하지 않음)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from gui_desktop.balance_summary import normalize_domestic_symbol
from kis_core.config import ProfileKind


def _sanitize_code_list(raw: object, *, max_len: int) -> list[str]:
    if not isinstance(raw, list):
        return []
    out: list[str] = []
    for x in raw:
        s = normalize_domestic_symbol(str(x).strip())
        if len(s) == 6 and s not in out:
            out.append(s)
        if len(out) >= max_len:
            break
    return out


@dataclass
class GuiPersistentSettings:
    """지속 저장 스키마."""

    schema: int = 4
    startup_profile_kind: str = ProfileKind.PAPER.value
    # 잔고 조회 편의 (선택): KIS 증권 계좌 CANO·상품코드
    account_cano: str = ""
    account_acnt_prdt_cd: str = "01"
    # 관심·최근 종목 (6자리 코드)
    hts_watchlist_codes: list[str] = field(default_factory=list)
    hts_recent_quote_codes: list[str] = field(default_factory=list)
    # HTS UI (schema ≥ 3 권장)
    hts_use_tabbed_shell: bool = True
    hts_chart_show_ma: bool = False
    hts_chart_ma_period: int = 20
    hts_ws_show_env_banner: bool = True
    hts_quote_auto_refresh_sec: int = 0  # 0이면 미사용


def gui_settings_path() -> Path:
    from kis_core.user_paths import user_data_root

    root = user_data_root()
    root.mkdir(parents=True, exist_ok=True)
    return root / "gui_settings.json"


def _as_bool(v: object, default: bool) -> bool:
    if isinstance(v, bool):
        return v
    return default


def _as_int(v: object, default: int, *, lo: int, hi: int) -> int:
    try:
        n = int(v)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, n))


def load_gui_settings() -> GuiPersistentSettings:
    p = gui_settings_path()
    if not p.is_file():
        return GuiPersistentSettings()
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return GuiPersistentSettings()
    if not isinstance(raw, dict):
        return GuiPersistentSettings()
    startup = raw.get("startup_profile_kind", ProfileKind.PAPER.value)
    if startup not in (ProfileKind.PAPER.value, ProfileKind.LIVE.value):
        startup = ProfileKind.PAPER.value
    try:
        sch = int(raw.get("schema", 1))
    except (TypeError, ValueError):
        sch = 1
    cano_s = raw.get("account_cano", "")
    cano = str(cano_s).strip() if isinstance(cano_s, (str, int, float)) else ""
    prdt_s = raw.get("account_acnt_prdt_cd", "01")
    prdt = str(prdt_s).strip() if isinstance(prdt_s, (str, int, float)) else "01"
    if not prdt:
        prdt = "01"
    wl = _sanitize_code_list(raw.get("hts_watchlist_codes"), max_len=80)
    rc = _sanitize_code_list(raw.get("hts_recent_quote_codes"), max_len=30)[-30:]
    return GuiPersistentSettings(
        schema=max(sch, 4),
        startup_profile_kind=startup,
        account_cano=cano,
        account_acnt_prdt_cd=prdt,
        hts_watchlist_codes=wl,
        hts_recent_quote_codes=rc,
        hts_use_tabbed_shell=_as_bool(raw.get("hts_use_tabbed_shell"), True),
        hts_chart_show_ma=_as_bool(raw.get("hts_chart_show_ma"), False),
        hts_chart_ma_period=_as_int(raw.get("hts_chart_ma_period"), 20, lo=2, hi=240),
        hts_ws_show_env_banner=_as_bool(raw.get("hts_ws_show_env_banner"), True),
        hts_quote_auto_refresh_sec=_as_int(raw.get("hts_quote_auto_refresh_sec"), 0, lo=0, hi=3600),
    )


def save_gui_settings(gs: GuiPersistentSettings) -> None:
    gs.schema = max(gs.schema, 4)
    gs.hts_watchlist_codes = _sanitize_code_list(gs.hts_watchlist_codes, max_len=80)
    gs.hts_recent_quote_codes = _sanitize_code_list(gs.hts_recent_quote_codes[-40:], max_len=30)[-30:]
    p = gui_settings_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(asdict(gs), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def persist_account_fields(*, cano: str, acnt_prdt_cd: str) -> GuiPersistentSettings:
    gs = load_gui_settings()
    gs.account_cano = cano.strip()
    gs.account_acnt_prdt_cd = acnt_prdt_cd.strip() or "01"
    save_gui_settings(gs)
    return gs


def save_startup_profile_kind(kind: str) -> None:
    if kind not in (ProfileKind.PAPER.value, ProfileKind.LIVE.value):
        return
    gs = load_gui_settings()
    gs.startup_profile_kind = kind
    save_gui_settings(gs)


def touch_recent_quote_symbol(code: str) -> None:
    c = normalize_domestic_symbol(code)
    if len(c) != 6:
        return
    gs = load_gui_settings()
    seq = [x for x in gs.hts_recent_quote_codes if x != c]
    seq.append(c)
    gs.hts_recent_quote_codes = seq[-30:]
    save_gui_settings(gs)


def add_watchlist_symbol(code: str) -> None:
    c = normalize_domestic_symbol(code)
    if len(c) != 6:
        return
    gs = load_gui_settings()
    if c in gs.hts_watchlist_codes:
        return
    gs.hts_watchlist_codes = (gs.hts_watchlist_codes + [c])[:80]
    save_gui_settings(gs)


def remove_watchlist_symbol(code: str) -> None:
    c = normalize_domestic_symbol(code)
    if len(c) != 6:
        return
    gs = load_gui_settings()
    gs.hts_watchlist_codes = [x for x in gs.hts_watchlist_codes if x != c]
    save_gui_settings(gs)

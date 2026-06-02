"""데스크톱 gui_settings.json과 동일 경로·스키마 (PySide 의존 없음)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from ast_mobile.balance_summary import normalize_domestic_symbol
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
    schema: int = 4
    startup_profile_kind: str = ProfileKind.PAPER.value
    account_cano: str = ""
    account_acnt_prdt_cd: str = "01"
    hts_watchlist_codes: list[str] = field(default_factory=list)
    hts_recent_quote_codes: list[str] = field(default_factory=list)
    hts_use_tabbed_shell: bool = True
    hts_chart_show_ma: bool = False
    hts_chart_ma_period: int = 20
    hts_ws_show_env_banner: bool = True
    hts_quote_auto_refresh_sec: int = 0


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


def resolve_default_account_from_secrets(*, profile_kind: str) -> tuple[str, str] | None:
    """Resolve (cano, prdt) for 'no input' mobile/server flows.

    KIS OpenAPI generally requires CANO/ACNT_PRDT_CD, but does not expose a
    general-purpose account listing endpoint. For personal use, we therefore
    prefer encrypted secrets as the source of truth.
    """

    try:
        from yst_credentials import load_credentials

        creds = load_credentials()
        canos = creds.accounts_for_profile(profile_kind)
        cano = canos[0].strip() if canos else ""
        if len(cano) != 8 or not cano.isdigit():
            return None
        gs = load_gui_settings()
        prdt = (gs.account_acnt_prdt_cd or "01").strip() or "01"
        if len(prdt) != 2 or not prdt.isdigit():
            prdt = "01"
        return cano, prdt
    except Exception:
        return None


def save_startup_profile_kind(kind: str) -> None:
    if kind not in (ProfileKind.PAPER.value, ProfileKind.LIVE.value):
        return
    gs = load_gui_settings()
    gs.startup_profile_kind = kind
    save_gui_settings(gs)

"""앱 재시작 후에도 유지되는 GUI 설정(평문 비밀번호는 저장하지 않음)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from kis_core.config import ProfileKind


@dataclass
class GuiPersistentSettings:
    """지속 저장 스키마."""

    schema: int = 3
    startup_profile_kind: str = ProfileKind.PAPER.value
    # 잔고 조회 편의 (선택): KIS 증권 계좌 CANO·상품코드
    account_cano: str = ""
    account_acnt_prdt_cd: str = "01"
    # HTS UI (schema ≥ 3 권장)
    hts_use_tabbed_shell: bool = True
    hts_chart_show_ma: bool = False
    hts_chart_ma_period: int = 20
    hts_ws_show_env_banner: bool = True
    hts_quote_auto_refresh_sec: int = 0  # 0이면 미사용


def gui_settings_path() -> Path:
    root = Path.home() / ".auto_stock_trading"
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
    return GuiPersistentSettings(
        schema=max(sch, 3),
        startup_profile_kind=startup,
        account_cano=cano,
        account_acnt_prdt_cd=prdt,
        hts_use_tabbed_shell=_as_bool(raw.get("hts_use_tabbed_shell"), True),
        hts_chart_show_ma=_as_bool(raw.get("hts_chart_show_ma"), False),
        hts_chart_ma_period=_as_int(raw.get("hts_chart_ma_period"), 20, lo=2, hi=240),
        hts_ws_show_env_banner=_as_bool(raw.get("hts_ws_show_env_banner"), True),
        hts_quote_auto_refresh_sec=_as_int(raw.get("hts_quote_auto_refresh_sec"), 0, lo=0, hi=3600),
    )


def save_gui_settings(gs: GuiPersistentSettings) -> None:
    gs.schema = max(gs.schema, 3)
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

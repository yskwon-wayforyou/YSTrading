"""앱 재시작 후에도 유지되는 GUI 설정(평문 비밀번호는 저장하지 않음)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from kis_core.config import ProfileKind


@dataclass
class GuiPersistentSettings:
    """지속 저장 스키마."""

    schema: int = 1
    # 시작·재시작 시 ``QComboBox`` 에 반영되는 프로필 (모의 우선 기본값).
    startup_profile_kind: str = ProfileKind.PAPER.value


def gui_settings_path() -> Path:
    root = Path.home() / ".auto_stock_trading"
    root.mkdir(parents=True, exist_ok=True)
    return root / "gui_settings.json"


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
    return GuiPersistentSettings(schema=sch, startup_profile_kind=startup)


def save_gui_settings(gs: GuiPersistentSettings) -> None:
    p = gui_settings_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(asdict(gs), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def save_startup_profile_kind(kind: str) -> None:
    if kind not in (ProfileKind.PAPER.value, ProfileKind.LIVE.value):
        return
    gs = load_gui_settings()
    gs.startup_profile_kind = kind
    save_gui_settings(gs)

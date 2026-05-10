from gui_desktop.gui_settings import (
    GuiPersistentSettings,
    gui_settings_path,
    load_gui_settings,
    save_gui_settings,
)
from kis_core.config import ProfileKind


def test_gui_settings_roundtrip(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr("gui_desktop.gui_settings.gui_settings_path", lambda: tmp_path / "gui_settings.json")
    save_gui_settings(GuiPersistentSettings(startup_profile_kind=ProfileKind.LIVE.value))
    gs = load_gui_settings()
    assert gs.startup_profile_kind == ProfileKind.LIVE.value

    save_gui_settings(GuiPersistentSettings(startup_profile_kind=ProfileKind.PAPER.value))
    gs2 = load_gui_settings()
    assert gs2.startup_profile_kind == ProfileKind.PAPER.value


def test_gui_settings_path_name() -> None:
    assert gui_settings_path().name == "gui_settings.json"

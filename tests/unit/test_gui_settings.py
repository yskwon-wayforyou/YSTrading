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


def test_gui_settings_account_fields(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr("gui_desktop.gui_settings.gui_settings_path", lambda: tmp_path / "gui_settings.json")
    from gui_desktop.gui_settings import persist_account_fields

    gs = persist_account_fields(cano="87654321", acnt_prdt_cd="03")
    assert gs.account_cano == "87654321"
    assert gs.account_acnt_prdt_cd == "03"

    gs2 = load_gui_settings()
    assert gs2.account_cano == "87654321"


def test_optional_dotenv(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("AST_FOO_TEST_X", raising=False)
    p = tmp_path / ".env"
    p.write_text("AST_FOO_TEST_X=fromfile\n# comment\n", encoding="utf-8")
    from gui_desktop.env_bootstrap import load_optional_dotenv

    load_optional_dotenv([p])
    import os

    assert os.environ.get("AST_FOO_TEST_X") == "fromfile"

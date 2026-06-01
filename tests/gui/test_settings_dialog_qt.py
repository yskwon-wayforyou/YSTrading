"""설정 다이얼로그: 확인/취소·볼트 저장·시작 프로필 반영(Qt 위젯 이벤트)."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.local_full_gui
from cryptography.fernet import Fernet
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialogButtonBox, QMessageBox

from gui_desktop.gui_settings import load_gui_settings
from gui_desktop.settings_dialog import SettingsDialog
from kis_core.config import ProfileKind
from kis_core.kis_vault import load_kis_vault, user_kis_vault_path


@pytest.fixture
def isolated_dialog_home(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))


def test_settings_dialog_ok_saves_vault_and_live_startup(
    qtbot,
    isolated_dialog_home,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AST_KIS_VAULT_KEY", Fernet.generate_key().decode("ascii"))
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    dlg = SettingsDialog(None, startup_profile_kind=ProfileKind.PAPER.value, seed_vault_doc={}, seed_from_main=None)
    qtbot.addWidget(dlg)
    dlg._paper_key.setText("pk")
    dlg._paper_sec.setText("ps")
    dlg._live_key.setText("lk")
    dlg._live_sec.setText("ls")
    dlg._rb_live.setChecked(True)

    box = dlg.findChild(QDialogButtonBox)
    assert box is not None
    ok_btn = box.button(QDialogButtonBox.StandardButton.Ok)
    qtbot.mouseClick(ok_btn, Qt.MouseButton.LeftButton)
    qtbot.wait(300)

    # gui_settings.json 저장은 MainWindow.open_settings 가 담당한다(다이얼로그만으로는 파일 미갱신).
    assert dlg.startup_profile_kind() == ProfileKind.LIVE.value
    vpath = user_kis_vault_path()
    assert vpath.is_file()
    vault = load_kis_vault(vpath)
    assert vault[ProfileKind.PAPER.value]["app_key"] == "pk"
    assert vault[ProfileKind.LIVE.value]["app_key"] == "lk"


def test_settings_dialog_cancel_does_not_change_startup(
    qtbot,
    isolated_dialog_home,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AST_KIS_VAULT_KEY", Fernet.generate_key().decode("ascii"))
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    before = load_gui_settings().startup_profile_kind
    dlg = SettingsDialog(None, startup_profile_kind=before, seed_vault_doc={}, seed_from_main=None)
    qtbot.addWidget(dlg)
    dlg._rb_live.setChecked(True)

    box = dlg.findChild(QDialogButtonBox)
    cancel_btn = box.button(QDialogButtonBox.StandardButton.Cancel)
    qtbot.mouseClick(cancel_btn, Qt.MouseButton.LeftButton)
    qtbot.wait(100)

    assert load_gui_settings().startup_profile_kind == before


def test_settings_dialog_ok_without_vault_key_warns_and_skips_encrypted_save(
    qtbot,
    isolated_dialog_home,
    monkeypatch,
) -> None:
    """키는 모두 있어도 AST_KIS_VAULT_KEY 없으면 볼트만 생략하고 계좌·프로필은 저장합니다."""

    monkeypatch.delenv("AST_KIS_VAULT_KEY", raising=False)
    crit: list[str] = []
    warns: list[str] = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: crit.append(str(a[2]) if len(a) > 2 else ""))

    dlg = SettingsDialog(None, startup_profile_kind=ProfileKind.PAPER.value, seed_vault_doc={}, seed_from_main=None)
    qtbot.addWidget(dlg)
    dlg._paper_key.setText("pk")
    dlg._paper_sec.setText("ps")
    dlg._live_key.setText("lk")
    dlg._live_sec.setText("ls")

    box = dlg.findChild(QDialogButtonBox)
    ok_btn = box.button(QDialogButtonBox.StandardButton.Ok)
    qtbot.mouseClick(ok_btn, Qt.MouseButton.LeftButton)
    qtbot.wait(300)

    assert not crit
    assert warns
    gs = load_gui_settings()
    assert gs.startup_profile_kind == ProfileKind.PAPER.value
    vpath = user_kis_vault_path()
    assert not vpath.is_file()

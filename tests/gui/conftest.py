import asyncio
import os
from pathlib import Path

import pytest
from PySide6.QtWidgets import QMessageBox


@pytest.fixture
def isolated_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("AST_KIS_AUTOLOAD_VAULT", "0")
    return tmp_path


@pytest.fixture
def isolated_home_vault_autoload(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """HOME 격리; 볼트 자동 로드 기본값(환경변수 미설정 시 on)을 유지한다."""

    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("AST_KIS_AUTOLOAD_VAULT", raising=False)
    return tmp_path


@pytest.fixture
def unblock_run_blocking(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "gui_desktop.main.run_blocking",
        lambda coro: asyncio.run(coro),
    )


@pytest.fixture
def noop_message_boxes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *a, **k: QMessageBox.StandardButton.Yes,
    )


@pytest.fixture
def main_window(qtbot, isolated_home: Path, unblock_run_blocking, noop_message_boxes):
    """MainWindow 가 AST_ARTIFACT_DIR 전역 환경을 건드리므로 픽스처 티어다운에서 복구한다."""

    assert isolated_home.is_dir()
    from gui_desktop.main import MainWindow

    prev_art = os.environ.get("AST_ARTIFACT_DIR")
    win = MainWindow()
    qtbot.addWidget(win)
    yield win
    if prev_art is None:
        os.environ.pop("AST_ARTIFACT_DIR", None)
    else:
        os.environ["AST_ARTIFACT_DIR"] = prev_art

import asyncio
import concurrent.futures
import os
from pathlib import Path

import pytest
from PySide6.QtWidgets import QMessageBox


def _run_blocking_qt_respx_safe(coro):
    """respx + Qt 메인 스레드에서 ``asyncio.run`` 이 교착될 수 있어 테스트 전용으로 분리한다."""

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(lambda: asyncio.run(coro)).result(timeout=120)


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
        "gui_desktop.async_util.run_blocking",
        _run_blocking_qt_respx_safe,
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


@pytest.fixture(autouse=True)
def _gui_tests_show_cred_panel(monkeypatch: pytest.MonkeyPatch) -> None:
    """TradingQuickPanel 자격증명 폼은 기본 접힘; 회귀는 위젯이 보이거나 동일 부모 안에 존재."""

    monkeypatch.setenv("AST_GUI_SHOW_CREDS_PANEL", "1")


@pytest.fixture(autouse=True)
def _gui_test_force_classic_tabs(monkeypatch: pytest.MonkeyPatch) -> None:
    """탭 셸에서는 버튼 클릭 헤드리스 회귀가 깨질 수 있어 기본은 단일(빠른 매매) 패널."""

    monkeypatch.setenv("AST_GUI_TABBED", "0")


def _main_window_impl(qtbot, isolated_home: Path) -> object:
    assert isolated_home.is_dir()
    from gui_desktop.main import MainWindow

    prev_art = os.environ.get("AST_ARTIFACT_DIR")
    win = MainWindow()
    qtbot.addWidget(win)
    win.show()
    return win, prev_art


@pytest.fixture
def main_window(qtbot, isolated_home: Path, unblock_run_blocking, noop_message_boxes):
    """MainWindow 가 AST_ARTIFACT_DIR 전역 환경을 건드리므로 픽스처 티어다운에서 복구한다."""

    win, prev_art = _main_window_impl(qtbot, isolated_home)
    yield win
    if prev_art is None:
        os.environ.pop("AST_ARTIFACT_DIR", None)
    else:
        os.environ["AST_ARTIFACT_DIR"] = prev_art


@pytest.fixture
def main_window_tabs(qtbot, isolated_home: Path, unblock_run_blocking, noop_message_boxes, monkeypatch):
    """시세·차트 탭 테스트 전용 (AST_GUI_TABBED 억제 해제)."""

    monkeypatch.delenv("AST_GUI_TABBED", raising=False)
    win, prev_art = _main_window_impl(qtbot, isolated_home)
    yield win
    if prev_art is None:
        os.environ.pop("AST_ARTIFACT_DIR", None)
    else:
        os.environ["AST_ARTIFACT_DIR"] = prev_art

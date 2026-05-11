"""MainWindow 추가 시나리오: 매도·실전 확인·경계값·프로필·볼트·호스트 불일치·비정상 API·유틸."""

from __future__ import annotations

import os
import re

import httpx
import pytest
import respx
from cryptography.fernet import Fernet
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QMessageBox

from gui.test_helpers import (
    fill_live_profile_fields,
    fill_paper_profile_fields,
    fill_valid_cano_for_orders,
    recent_event_types,
    wait_for_log_event,
)
from kis_core.config import DEFAULT_KIS_LIVE_BASE_URL_STR, DEFAULT_KIS_PAPER_BASE_URL_STR, ProfileKind
from kis_core.kis_vault import user_kis_vault_path, write_kis_vault

BASE_P = DEFAULT_KIS_PAPER_BASE_URL_STR.rstrip("/")
BASE_L = DEFAULT_KIS_LIVE_BASE_URL_STR.rstrip("/")


def _tok_ok() -> httpx.Response:
    return httpx.Response(
        200,
        json={"access_token": "mock-access", "expires_in": 3600, "token_type": "Bearer"},
    )


def _ok_rt() -> httpx.Response:
    return httpx.Response(200, json={"rt_cd": "0", "msg1": "ok"})


@respx.mock
def test_balance_paper_get_uses_paper_tr_id(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    bal_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/inquire-balance")
    bal = respx.get(bal_re).mock(return_value=_ok_rt())

    fill_paper_profile_fields(main_window)
    main_window.cano.setText("12345678")
    main_window.acnt_prdt.setText("01")

    qtbot.mouseClick(main_window.btn_bal, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: bal.called, timeout=5000)
    assert bal.calls[0].request.headers["tr_id"] == "VTTC8434R"


@respx.mock
def test_balance_live_get_uses_live_tr_id(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_L}/oauth2/tokenP").mock(return_value=_tok_ok())
    bal_re = re.compile(rf"^{re.escape(BASE_L)}/uapi/domestic-stock/v1/trading/inquire-balance")
    bal = respx.get(bal_re).mock(return_value=_ok_rt())

    fill_live_profile_fields(main_window)
    main_window.cano.setText("12345678")
    main_window.acnt_prdt.setText("01")

    qtbot.mouseClick(main_window.btn_bal, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: bal.called, timeout=5000)
    assert bal.calls[0].request.headers["tr_id"] == "TTTC8434R"


@respx.mock
def test_order_paper_buy_uses_paper_buy_tr(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=_ok_rt())

    fill_paper_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)
    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)

    qtbot.waitUntil(lambda: order.called, timeout=5000)
    assert order.calls[0].request.headers["tr_id"] == "VTTC0802U"


@respx.mock
def test_scenario_paper_sell_order_uses_correct_tr(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=_ok_rt())

    fill_paper_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)
    qtbot.mouseClick(main_window.btn_sell, Qt.MouseButton.LeftButton)

    qtbot.waitUntil(lambda: order.called, timeout=5000)
    assert order.calls[0].request.headers["tr_id"] == "VTTC0801U"
    assert "order_response" in recent_event_types(main_window)


@respx.mock
def test_scenario_live_buy_order_confirmed_uses_buy_tr(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Yes)

    respx.post(f"{BASE_L}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_L)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=_ok_rt())

    fill_live_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)
    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)

    qtbot.waitUntil(lambda: order.called, timeout=5000)
    assert order.calls[0].request.headers["tr_id"] == "TTTC0802U"


@respx.mock
def test_scenario_live_sell_order_confirmed_uses_sell_tr(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Yes)

    respx.post(f"{BASE_L}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_L)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=_ok_rt())

    fill_live_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)
    qtbot.mouseClick(main_window.btn_sell, Qt.MouseButton.LeftButton)

    qtbot.waitUntil(lambda: order.called, timeout=5000)
    assert order.calls[0].request.headers["tr_id"] == "TTTC0801U"


@respx.mock
def test_scenario_live_sell_user_denies_no_http(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.No)

    respx.post(f"{BASE_L}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_L)}/uapi/domestic-stock/v1/trading/order-cash$")
    order = respx.post(ord_re).mock(return_value=_ok_rt())

    fill_live_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)
    qtbot.mouseClick(main_window.btn_sell, Qt.MouseButton.LeftButton)
    qtbot.wait(300)
    assert not order.called


def test_boundary_acnt_prdt_invalid_shows_warning(main_window, qtbot, monkeypatch) -> None:
    warns: list[str] = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))

    fill_paper_profile_fields(main_window)
    main_window.cano.setText("12345678")
    main_window.acnt_prdt.setText("1")

    qtbot.mouseClick(main_window.btn_bal, Qt.MouseButton.LeftButton)
    qtbot.wait(300)
    assert any("2자리" in w for w in warns)


def test_boundary_order_invalid_limit_price_non_positive(main_window, qtbot, monkeypatch) -> None:
    warns: list[str] = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))

    fill_paper_profile_fields(main_window)
    main_window.sym.setText("005930")
    main_window.qty.setText("1")
    main_window.px.setText("0")

    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(300)
    assert warns


def test_boundary_order_price_not_integer(main_window, qtbot, monkeypatch) -> None:
    warns: list[str] = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))

    fill_paper_profile_fields(main_window)
    main_window.sym.setText("005930")
    main_window.qty.setText("1")
    main_window.px.setText("12.5")

    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(300)
    merged = "".join(warns).lower()
    assert "invalid" in merged or "literal" in merged or "parameter" in merged


@respx.mock
def test_abnormal_paper_ping_profile_host_mismatch(main_window, qtbot, monkeypatch) -> None:
    crit: list[str] = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: crit.append(str(a[2]) if len(a) > 2 else ""))

    fill_paper_profile_fields(main_window)
    main_window.paper_base_url.setText(DEFAULT_KIS_LIVE_BASE_URL_STR)

    qtbot.mouseClick(main_window.btn_ping, Qt.MouseButton.LeftButton)
    qtbot.wait(500)

    merged = "".join(crit)
    assert "paper" in merged.lower() or "live" in merged.lower() or "host" in merged.lower()


@respx.mock
def test_abnormal_order_rt_cd_raises(main_window, qtbot, monkeypatch) -> None:
    crit: list[str] = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: crit.append(str(a[2]) if len(a) > 2 else ""))

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    ord_re = re.compile(rf"^{re.escape(BASE_P)}/uapi/domestic-stock/v1/trading/order-cash$")
    respx.post(ord_re).mock(return_value=httpx.Response(200, json={"rt_cd": "1", "msg1": "ord_fail"}))

    fill_paper_profile_fields(main_window)
    fill_valid_cano_for_orders(main_window)
    qtbot.mouseClick(main_window.btn_buy, Qt.MouseButton.LeftButton)
    qtbot.wait(800)

    assert crit
    merged = "".join(crit).lower()
    assert "fail" in merged or "1" in merged or "오류" in merged or "order" in merged


def test_ui_profile_combo_live_updates_banner(main_window, qtbot) -> None:
    main_window.set_profile_kind(ProfileKind.LIVE.value)
    qtbot.wait(50)
    assert "실계좌" in main_window._banner.text()


def test_ui_profile_combo_paper_updates_banner(main_window, qtbot) -> None:
    main_window.set_profile_kind(ProfileKind.LIVE.value)
    qtbot.wait(50)
    main_window.set_profile_kind(ProfileKind.PAPER.value)
    qtbot.wait(50)
    assert "모의투자" in main_window._banner.text()


@respx.mock
def test_scenario_export_events_jsonl_logged(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    respx.post(f"{BASE_P}/oauth2/tokenP").mock(return_value=_tok_ok())
    fill_paper_profile_fields(main_window)
    qtbot.mouseClick(main_window.btn_ping, Qt.MouseButton.LeftButton)
    wait_for_log_event(main_window, qtbot, "connection_ok")

    qtbot.mouseClick(main_window.btn_export_events, Qt.MouseButton.LeftButton)
    wait_for_log_event(main_window, qtbot, "events_exported")

    exp = main_window._prefs.data_dir / "events_export.jsonl"
    assert exp.is_file()
    rows = exp.read_text(encoding="utf-8").strip().splitlines()
    assert len(rows) >= 2


def test_scenario_addon_env_reload_logs(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    qtbot.mouseClick(main_window.btn_art_apply, Qt.MouseButton.LeftButton)
    wait_for_log_event(main_window, qtbot, "addon_reloaded")


def test_scenario_model_hint_logs(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    qtbot.mouseClick(main_window.btn_model_hint, Qt.MouseButton.LeftButton)
    wait_for_log_event(main_window, qtbot, "model_hint")


def test_vault_save_without_ast_key_warning(main_window, qtbot, monkeypatch, isolated_home) -> None:
    _ = isolated_home
    warns: list[str] = []
    monkeypatch.delenv("AST_KIS_VAULT_KEY", raising=False)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))

    fill_paper_profile_fields(main_window)
    qtbot.mouseClick(main_window.btn_vault_save, Qt.MouseButton.LeftButton)
    qtbot.wait(200)

    merged = "".join(warns)
    assert "Fernet" in merged or "보안키" in merged


def test_vault_save_partial_credentials_warning(main_window, qtbot, monkeypatch) -> None:
    warns: list[str] = []
    monkeypatch.setenv("AST_KIS_VAULT_KEY", Fernet.generate_key().decode("ascii"))
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))

    fill_paper_profile_fields(main_window)
    main_window.live_app_key.clear()

    qtbot.mouseClick(main_window.btn_vault_save, Qt.MouseButton.LeftButton)
    qtbot.wait(200)
    assert warns


def test_vault_save_success_writes_file_and_audit(main_window, qtbot, monkeypatch, isolated_home) -> None:
    _ = isolated_home
    monkeypatch.setenv("AST_KIS_VAULT_KEY", Fernet.generate_key().decode("ascii"))
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    fill_paper_profile_fields(main_window)
    qtbot.mouseClick(main_window.btn_vault_save, Qt.MouseButton.LeftButton)
    wait_for_log_event(main_window, qtbot, "vault_saved")

    vpath = user_kis_vault_path()
    assert vpath.is_file()


def test_gui_settings_persist_cano_on_editing_finished(main_window, qtbot, isolated_home) -> None:
    _ = isolated_home
    from gui_desktop.gui_settings import load_gui_settings

    main_window.cano.setText("87654321")
    main_window.cano.editingFinished.emit()
    qtbot.wait(100)

    gs = load_gui_settings()
    assert gs.account_cano == "87654321"


def test_scenario_main_open_settings_persists_startup_profile(
    main_window,
    qtbot,
    monkeypatch,
    isolated_home,
) -> None:
    _ = isolated_home
    monkeypatch.setenv("AST_KIS_VAULT_KEY", Fernet.generate_key().decode("ascii"))
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    from gui_desktop import settings_dialog as sd
    from gui_desktop.gui_settings import load_gui_settings

    def exec_prefill_accept(self) -> int:
        self._paper_key.setText("mpk")
        self._paper_sec.setText("mps")
        self._live_key.setText("mlk")
        self._live_sec.setText("mls")
        self._rb_live.setChecked(True)
        self._on_accept()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(sd.SettingsDialog, "exec", exec_prefill_accept)

    main_window.open_settings()
    qtbot.wait(200)

    assert load_gui_settings().startup_profile_kind == ProfileKind.LIVE.value
    assert main_window.current_profile_kind() == ProfileKind.LIVE.value


def test_train_demo_without_ml_shows_warning(main_window, qtbot, monkeypatch) -> None:
    """ML extras 미설치 환경(CI 기본)에서 경로 확인."""

    warns: list[str] = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: warns.append(str(a[2]) if len(a) > 2 else ""))

    try:
        import sklearn  # noqa: F401
    except ImportError:
        qtbot.mouseClick(main_window.btn_train_demo, Qt.MouseButton.LeftButton)
        qtbot.wait(500)
        big = "".join(warns)
        assert "scikit" in big.lower() or "ml" in big.lower() or "pip" in big.lower() or "설치" in big or "학습" in big
    else:
        pytest.skip("sklearn installed; use local_full_gui train test instead")


@pytest.mark.local_full_gui
def test_scenario_train_demo_qt_when_sklearn_available(main_window, qtbot, monkeypatch) -> None:
    pytest.importorskip("sklearn")
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)

    art = main_window._prefs.data_dir / "ml_test_artifacts"
    main_window.artifact_dir.setText(str(art))

    qtbot.mouseClick(main_window.btn_train_demo, Qt.MouseButton.LeftButton)
    wait_for_log_event(main_window, qtbot, "train_demo_ok", timeout_ms=120_000)
    assert (art / "model.joblib").is_file()


def test_startup_autoload_vault_fills_form(
    qtbot,
    isolated_home_vault_autoload,
    unblock_run_blocking,
    noop_message_boxes,
    monkeypatch,
) -> None:
    monkeypatch.setenv("AST_KIS_VAULT_KEY", Fernet.generate_key().decode("ascii"))
    doc = {
        "schema": 1,
        ProfileKind.PAPER.value: {
            "app_key": "VAULT_P_KEY",
            "app_secret": "VAULT_P_SEC",
            "base_url": DEFAULT_KIS_PAPER_BASE_URL_STR,
        },
        ProfileKind.LIVE.value: {
            "app_key": "VAULT_L_KEY",
            "app_secret": "VAULT_L_SEC",
            "base_url": DEFAULT_KIS_LIVE_BASE_URL_STR,
        },
    }
    write_kis_vault(doc, user_kis_vault_path())

    from gui_desktop.main import MainWindow

    prev_art = os.environ.get("AST_ARTIFACT_DIR")
    mw2 = MainWindow()
    qtbot.addWidget(mw2)
    try:
        assert mw2.paper_app_key.text() == "VAULT_P_KEY"
        assert mw2.live_app_key.text() == "VAULT_L_KEY"
    finally:
        mw2.close()
        if prev_art is None:
            os.environ.pop("AST_ARTIFACT_DIR", None)
        else:
            os.environ["AST_ARTIFACT_DIR"] = prev_art

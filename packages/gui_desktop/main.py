"""엔트리포인트: MainWindow = HTS 셸(MainShell) + 기존 qtbot 호환 별칭."""

from __future__ import annotations

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

from gui_desktop.env_bootstrap import default_dotenv_search_paths, load_optional_dotenv
from gui_desktop.hts_styles import apply_app_style
from gui_desktop.main_shell import MainShell

# pytest-qt / respx 회귀: MainWindow.xxx 가 TradingQuickPanel 위젯을 가리키도록 유지
_QUICK_WIDGET_EXPORTS: tuple[str, ...] = (
    "_banner",
    "_prefs",
    "_vault_path_label",
    "account_combo",
    "acnt_prdt",
    "artifact_dir",
    "btn_art_apply",
    "btn_bal",
    "btn_buy",
    "btn_export_events",
    "btn_fernet_key",
    "btn_model_hint",
    "btn_ping",
    "btn_sell",
    "btn_train_demo",
    "btn_vault_save",
    "btn_fill_qty_from_krw",
    "cano",
    "current_profile_kind",
    "order_amt_krw",
    "live_app_key",
    "live_app_secret",
    "live_base_url",
    "log_table",
    "lbl_order_notional",
    "paper_app_key",
    "paper_app_secret",
    "paper_base_url",
    "profile",
    "px",
    "qty",
    "refresh_account_combo",
    "set_profile_kind",
    "sym",
)


class MainWindow(MainShell):
    def __init__(self) -> None:
        super().__init__()
        self._bind_quick_widget_exports()

    def _bind_quick_widget_exports(self) -> None:
        q = self.quick
        for name in _QUICK_WIDGET_EXPORTS:
            setattr(self, name, getattr(q, name))
        self.open_settings = q.open_settings
        self.refresh_account_combo = q.refresh_account_combo


def _configure_app_logging() -> None:
    try:
        from yst_config import load_config
        from yst_logging import configure_logging_from_config

        configure_logging_from_config(load_config())
    except (FileNotFoundError, ImportError):
        pass


def main() -> None:
    load_optional_dotenv(default_dotenv_search_paths())
    _configure_app_logging()
    app = QApplication([])
    apply_app_style(app)
    mw = MainWindow()
    mw.resize(1100, 720)
    mw.show()
    smoke = float(__import__("os").environ.get("AST_GUI_SMOKE_SEC", "0") or "0")
    if smoke > 0:
        QTimer.singleShot(int(smoke * 1000), app.quit)
    raise SystemExit(app.exec())

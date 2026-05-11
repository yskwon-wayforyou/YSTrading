"""앱 전역 QSS · doc/26-ui-visual-spec-modern-fintech-ko.md 토큰 근사."""

from __future__ import annotations

from PySide6.QtWidgets import QApplication


def _global_qss() -> str:
    return """
    QWidget {
        background-color: #161a22;
        color: #ebeff5;
        font-size: 13px;
    }
    QMainWindow::separator {
        background: #2f3644;
        width: 3px;
        height: 3px;
    }
    QTabWidget::pane {
        border: 1px solid #2f3644;
        border-radius: 4px;
        top: -1px;
    }
    QTabBar::tab {
        background: #1e2430;
        color: #9aa4b8;
        padding: 7px 14px;
        border: 1px solid #2f3644;
        border-bottom: none;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        margin-right: 2px;
    }
    QTabBar::tab:selected {
        background: #253044;
        color: #ebeff5;
    }
    QTabBar::tab:hover {
        background: #2a3548;
        color: #ebeff5;
    }
    QMenuBar {
        background: #1e2430;
        color: #ebeff5;
        border-bottom: 1px solid #2f3644;
        padding: 2px;
    }
    QMenuBar::item:selected {
        background: #2563eb;
        color: #ffffff;
    }
    QMenu {
        background: #1e2430;
        color: #ebeff5;
        border: 1px solid #2f3644;
    }
    QMenu::item:selected {
        background: #2563eb;
        color: #ffffff;
    }
    QStatusBar {
        background: #1e2430;
        color: #9aa4b8;
        border-top: 1px solid #2f3644;
    }
    QLabel#htsDashboardHint {
        color: #9aa4b8;
    }
    QLabel#orderNotionalHint {
        color: #c7d4f0;
        font-weight: 600;
        padding: 4px 0;
    }
    QGroupBox {
        border: 1px solid #2f3644;
        border-radius: 6px;
        margin-top: 10px;
        padding-top: 8px;
    }
    QGroupBox:title {
        subcontrol-origin: margin;
        left: 8px;
        padding: 0 4px;
    }
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
        background: #161a22;
        border: 1px solid #2f3644;
        border-radius: 4px;
        padding: 4px 6px;
        selection-background-color: #2563eb;
    }
    QPushButton {
        background: #2a3548;
        border: 1px solid #3d4a61;
        border-radius: 4px;
        padding: 5px 10px;
    }
    QPushButton:hover {
        background: #33415a;
    }
    QPushButton:pressed {
        background: #253044;
    }
    QPushButton:disabled {
        color: #5c6577;
        background: #1c222c;
        border-color: #2f3644;
    }
    QTableWidget {
        gridline-color: #2f3644;
        background-color: #161a22;
        alternate-background-color: #1a1f29;
        selection-background-color: #1e3a5f;
    }
    QHeaderView::section {
        background: #1e2430;
        color: #9aa4b8;
        padding: 4px;
        border: 1px solid #2f3644;
    }
    QScrollBar:vertical {
        background: #161a22;
        width: 10px;
        margin: 0;
    }
    QScrollBar::handle:vertical {
        background: #3d4a61;
        min-height: 24px;
        border-radius: 4px;
    }
    QTextEdit {
        background: #161a22;
        border: 1px solid #2f3644;
        border-radius: 4px;
    }
    """


def apply_app_style(app: QApplication) -> None:
    app.setStyleSheet(_global_qss())

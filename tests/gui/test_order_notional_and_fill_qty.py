"""doc/30 TC-C2-GUI-03."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox

from gui.test_helpers import fill_paper_profile_fields


def test_order_notional_label_updates(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    fill_paper_profile_fields(main_window)
    main_window.qty.setText("3")
    main_window.px.setText("10000")
    qtbot.waitUntil(
        lambda: "30,000" in main_window.lbl_order_notional.text() or "30000" in main_window.lbl_order_notional.text(),
        timeout=2000,
    )


def test_fill_qty_from_krw(main_window, qtbot, monkeypatch) -> None:
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    fill_paper_profile_fields(main_window)
    main_window.px.setText("70000")
    main_window.order_amt_krw.setText("350000")
    qtbot.mouseClick(main_window.btn_fill_qty_from_krw, Qt.MouseButton.LeftButton)
    assert main_window.qty.text() == "5"

from __future__ import annotations

import pytest
from PySide6.QtWidgets import QApplication, QComboBox, QLineEdit

from gui_desktop.account_selector import (
    account_label,
    collect_account_refs,
    populate_account_combo,
    sync_hidden_account_fields,
)
from kis_core.domestic.accounts import KisAccountRef


pytestmark = [pytest.mark.unit]


@pytest.fixture(scope="module")
def _qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_account_label_format() -> None:
    assert account_label(KisAccountRef(cano="12345678", acnt_prdt_cd="01")) == "12345678-01"


def test_populate_and_sync_combo(_qapp, monkeypatch) -> None:
    from gui_desktop import account_selector as mod

    monkeypatch.setattr(
        mod,
        "collect_account_refs",
        lambda *, profile_kind: [KisAccountRef(cano="12345678", acnt_prdt_cd="01")],
    )
    combo = QComboBox()
    cano = QLineEdit()
    prdt = QLineEdit()
    populate_account_combo(combo, profile_kind="paper")
    assert combo.count() == 1
    ref = sync_hidden_account_fields(combo, cano_edit=cano, prdt_edit=prdt, persist=False)
    assert ref is not None
    assert cano.text() == "12345678"
    assert prdt.text() == "01"

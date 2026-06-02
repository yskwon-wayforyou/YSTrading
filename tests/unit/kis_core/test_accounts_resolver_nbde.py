from __future__ import annotations

import types

import pytest


pytestmark = [pytest.mark.unit]


def test_resolve_known_accounts_empty_when_no_sources(monkeypatch) -> None:
    from kis_core.domestic.accounts import resolve_known_accounts

    # make both imports fail
    monkeypatch.setitem(__import__("sys").modules, "yst_credentials", None)
    monkeypatch.setitem(__import__("sys").modules, "gui_desktop.gui_settings", None)

    out = resolve_known_accounts(profile_kind="paper")
    assert out == []


def test_resolve_known_accounts_from_gui_settings(monkeypatch) -> None:
    from kis_core.domestic.accounts import resolve_known_accounts

    mod = types.SimpleNamespace()

    class _GS:
        account_cano = "12345678"
        account_acnt_prdt_cd = "01"

    mod.load_gui_settings = lambda: _GS()  # type: ignore[assignment]
    monkeypatch.setitem(__import__("sys").modules, "gui_desktop.gui_settings", mod)
    monkeypatch.setitem(__import__("sys").modules, "yst_credentials", None)

    out = resolve_known_accounts(profile_kind="paper")
    assert len(out) == 1
    assert out[0].cano == "12345678"
    assert out[0].acnt_prdt_cd == "01"


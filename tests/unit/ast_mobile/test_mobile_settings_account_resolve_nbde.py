from __future__ import annotations

import types

import pytest


pytestmark = [pytest.mark.unit]


def test_resolve_default_account_from_secrets_none_on_import_error(monkeypatch) -> None:
    from ast_mobile.mobile_settings import resolve_default_account_from_secrets

    monkeypatch.setitem(__import__("sys").modules, "yst_credentials", None)
    out = resolve_default_account_from_secrets(profile_kind="paper")
    assert out is None


def test_resolve_default_account_from_secrets_returns_first(monkeypatch) -> None:
    from ast_mobile.mobile_settings import resolve_default_account_from_secrets

    class _Creds:
        def accounts_for_profile(self, _k: str):
            return ["12345678", "99999999"]

    mod = types.SimpleNamespace()
    mod.load_credentials = lambda: _Creds()  # type: ignore[assignment]
    monkeypatch.setitem(__import__("sys").modules, "yst_credentials", mod)

    # also stub gui_settings read
    from ast_mobile import mobile_settings as ms

    monkeypatch.setattr(ms, "load_gui_settings", lambda: ms.GuiPersistentSettings(account_acnt_prdt_cd="01"))

    out = resolve_default_account_from_secrets(profile_kind="paper")
    assert out == ("12345678", "01")


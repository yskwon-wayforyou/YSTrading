import json

import pytest
from cryptography.fernet import Fernet

from kis_core.kis_vault import KisVaultError, decrypt_vault_bytes, encrypt_vault_plaintext, profile_credentials


def test_vault_encrypt_decrypt_roundtrip(monkeypatch: pytest.MonkeyPatch) -> None:
    key = Fernet.generate_key()
    monkeypatch.setenv("AST_KIS_VAULT_KEY", key.decode())
    plain = {
        "schema": 1,
        "paper": {"app_key": "pk", "app_secret": "ps", "base_url": "https://paper.example.invalid"},
        "live": {"app_key": "lk", "app_secret": "ls"},
    }
    blob = encrypt_vault_plaintext(plain)
    got = decrypt_vault_bytes(blob)
    assert json.dumps(got, sort_keys=True) == json.dumps(plain, sort_keys=True)


def test_profile_credentials_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    key = Fernet.generate_key()
    monkeypatch.setenv("AST_KIS_VAULT_KEY", key.decode())
    plain = {"schema": 1, "paper": {"app_key": "a", "app_secret": "b"}}
    blob = encrypt_vault_plaintext(plain)
    doc = decrypt_vault_bytes(blob)
    cred = profile_credentials(doc, kind="paper")
    assert cred["app_key"] == "a"
    assert cred["app_secret"] == "b"
    with pytest.raises(KisVaultError):
        profile_credentials(doc, kind="live")

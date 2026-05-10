"""KIS AppKey / AppSecret 등을 Fernet으로 보관·복호화 (평문 저장 금지).

암호화 키는 환경 변수 ``AST_KIS_VAULT_KEY`` 로만 제공한다 — 저장소에 넣지 않는다."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from cryptography.fernet import Fernet, InvalidToken

from kis_core.errors import KisError


class KisVaultError(KisError):
    """Vault missing key, corrupt payload, or bad JSON."""


def default_vault_candidates() -> list[Path]:
    """Search order when ``AST_KIS_VAULT_PATH`` is unset (see ``resolve_vault_path``)."""

    return [
        Path.cwd() / "credentials" / "kis_vault.enc",
        Path.home() / ".auto_stock_trading" / "kis_vault.enc",
    ]


def resolve_vault_path() -> Path | None:
    env = os.environ.get("AST_KIS_VAULT_PATH")
    if env:
        p = Path(env).expanduser()
        return p if p.is_file() else None
    for p in default_vault_candidates():
        if p.is_file():
            return p
    return None


def _fernet() -> Fernet:
    raw = os.environ.get("AST_KIS_VAULT_KEY")
    if not raw or not raw.strip():
        raise KisVaultError(
            "Set AST_KIS_VAULT_KEY to the Fernet key (from `python scripts/kis_vault_tool.py gen-key`)."
        )
    try:
        return Fernet(raw.strip().encode("ascii"))
    except ValueError as e:
        raise KisVaultError(f"invalid AST_KIS_VAULT_KEY: {e}") from e


def encrypt_vault_plaintext(obj: dict[str, Any]) -> bytes:
    """Encrypt JSON-compatible dict."""

    blob = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return _fernet().encrypt(blob)


def decrypt_vault_bytes(data: bytes) -> dict[str, Any]:
    try:
        plain = _fernet().decrypt(data)
    except InvalidToken as e:
        raise KisVaultError("decryption failed (wrong AST_KIS_VAULT_KEY or corrupt file)") from e
    try:
        out = json.loads(plain.decode("utf-8"))
    except json.JSONDecodeError as e:
        raise KisVaultError("vault decrypted but JSON is invalid") from e
    if not isinstance(out, dict):
        raise KisVaultError("vault JSON must be an object")
    return out


def load_kis_vault(path: Path | None = None) -> dict[str, Any]:
    if path is not None:
        p = path.expanduser()
    else:
        resolved = resolve_vault_path()
        if resolved is None:
            raise KisVaultError("no vault file found (set AST_KIS_VAULT_PATH or place credentials/kis_vault.enc)")
        p = resolved
    if not p.is_file():
        raise KisVaultError(f"vault not found: {p}")
    return decrypt_vault_bytes(p.read_bytes())


def profile_credentials(vault: dict[str, Any], *, kind: str) -> dict[str, str]:
    """Return ``app_key``, ``app_secret``, optional ``base_url`` for ``paper`` | ``live``."""

    block = vault.get(kind)
    if not isinstance(block, dict):
        raise KisVaultError(f"vault missing '{kind}' object")
    ak = block.get("app_key")
    sec = block.get("app_secret")
    if not isinstance(ak, str) or not ak.strip():
        raise KisVaultError(f"vault.{kind}.app_key missing")
    if not isinstance(sec, str) or not sec.strip():
        raise KisVaultError(f"vault.{kind}.app_secret missing")
    out: dict[str, str] = {"app_key": ak.strip(), "app_secret": sec.strip()}
    bu = block.get("base_url")
    if isinstance(bu, str) and bu.strip():
        out["base_url"] = bu.strip()
    return out

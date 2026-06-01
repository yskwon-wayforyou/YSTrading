from __future__ import annotations

import os
from pathlib import Path


def _fernet_key_file() -> Path:
    from kis_core.user_paths import user_data_root

    return user_data_root() / ".fernet_key_env"


def bootstrap(files_dir: str, vault_key_from_prefs: str | None = None) -> None:
    """Chaquopy / MainActivity에서 호출: Android 앱 전용 홈을 filesDir로 맞추고 로컬 서버를 띄운다."""

    root = Path(files_dir)
    from kis_core.user_paths import USER_DATA_DIR

    (root / USER_DATA_DIR.name).mkdir(parents=True, exist_ok=True)
    os.environ["HOME"] = str(root.resolve())
    vk = (vault_key_from_prefs or "").strip()
    if vk:
        os.environ["AST_KIS_VAULT_KEY"] = vk
        _fernet_key_file().write_text(vk, encoding="utf-8")
    elif not os.environ.get("AST_KIS_VAULT_KEY", "").strip() and _fernet_key_file().is_file():
        os.environ["AST_KIS_VAULT_KEY"] = _fernet_key_file().read_text(encoding="utf-8").strip()

    from ast_mobile.local_server import ensure_server_running

    ensure_server_running()

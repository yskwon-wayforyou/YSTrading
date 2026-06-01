"""사용자 데이터 디렉터리 (설치 경로와 분리)."""

from __future__ import annotations

from pathlib import Path

PROJECT_NAME = "YSTrading"
LEGACY_USER_DATA_DIR = Path.home() / ".auto_stock_trading"
USER_DATA_DIR = Path.home() / ".YSTrading"


def user_data_root() -> Path:
    """신규 ``~/.YSTrading``; 기존 ``~/.auto_stock_trading`` 만 있으면 레거시를 쓴다."""
    if USER_DATA_DIR.is_dir() or not LEGACY_USER_DATA_DIR.is_dir():
        return USER_DATA_DIR
    return LEGACY_USER_DATA_DIR


def default_dotenv_search_paths() -> list[Path]:
    paths: list[Path] = [Path.cwd() / ".env", user_data_root() / ".env"]
    legacy_env = LEGACY_USER_DATA_DIR / ".env"
    if legacy_env.is_file() and legacy_env not in paths:
        paths.append(legacy_env)
    return paths

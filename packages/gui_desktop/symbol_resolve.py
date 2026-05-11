"""종목코드/이름 입력 → 6자리 코드."""

from __future__ import annotations

from gui_desktop.symbol_master import display_label_for_code, resolve_symbol


def symbol_display_label(code: str) -> str:
    """6자리 코드 → 간단 라벨."""

    return display_label_for_code(code)


def resolve_domestic_symbol_user_input(text: str) -> tuple[str, str | None]:
    """(6자리 코드, None) 또는 실패 시 ('', 짧은 안내)."""

    return resolve_symbol(text)

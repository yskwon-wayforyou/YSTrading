"""계좌 선택 UI — secrets/gui_settings 기반, 수동 CANO 입력 최소화."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QLineEdit

from gui_desktop.gui_settings import load_gui_settings, persist_account_fields
from kis_core.domestic.accounts import KisAccountRef, resolve_known_accounts


def account_label(ref: KisAccountRef) -> str:
    return f"{ref.cano}-{ref.acnt_prdt_cd}"


def _dedupe_refs(refs: list[KisAccountRef]) -> list[KisAccountRef]:
    seen: set[tuple[str, str]] = set()
    out: list[KisAccountRef] = []
    for r in refs:
        k = (r.cano, r.acnt_prdt_cd)
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return out


def collect_account_refs(*, profile_kind: str) -> list[KisAccountRef]:
    refs = list(resolve_known_accounts(profile_kind=profile_kind))
    gs = load_gui_settings()
    cano = (gs.account_cano or "").strip()
    prdt = (gs.account_acnt_prdt_cd or "01").strip() or "01"
    if len(cano) == 8 and cano.isdigit() and len(prdt) == 2 and prdt.isdigit():
        refs.append(KisAccountRef(cano=cano, acnt_prdt_cd=prdt))
    return _dedupe_refs(refs)


def populate_account_combo(
    combo: QComboBox,
    *,
    profile_kind: str,
    select: KisAccountRef | None = None,
) -> list[KisAccountRef]:
    """Fill combo; return resolved account list (may be empty)."""

    refs = collect_account_refs(profile_kind=profile_kind)
    combo.blockSignals(True)
    combo.clear()
    for ref in refs:
        combo.addItem(account_label(ref), userData=ref)
    combo.blockSignals(False)

    if not refs:
        combo.setToolTip("설정에서 계좌를 저장하거나 secrets.enc에 계좌를 등록하세요.")
        return refs

    pick = select
    if pick is None:
        gs = load_gui_settings()
        if gs.account_cano:
            pick = KisAccountRef(cano=gs.account_cano.strip(), acnt_prdt_cd=gs.account_acnt_prdt_cd or "01")
    if pick is not None:
        for i, ref in enumerate(refs):
            if ref.cano == pick.cano and ref.acnt_prdt_cd == pick.acnt_prdt_cd:
                combo.setCurrentIndex(i)
                break
        else:
            combo.setCurrentIndex(0)
    else:
        combo.setCurrentIndex(0)
    combo.setToolTip("잔고·주문에 사용할 계좌입니다.")
    return refs


def combo_selected_account(combo: QComboBox) -> KisAccountRef | None:
    data = combo.currentData(Qt.ItemDataRole.UserRole)
    if isinstance(data, KisAccountRef):
        return data
    return None


def sync_hidden_account_fields(
    combo: QComboBox,
    *,
    cano_edit: QLineEdit,
    prdt_edit: QLineEdit,
    persist: bool = True,
) -> KisAccountRef | None:
    """Keep legacy cano/prdt line edits in sync for tests and order paths."""

    ref = combo_selected_account(combo)
    if ref is None:
        return None
    cano_edit.setText(ref.cano)
    prdt_edit.setText(ref.acnt_prdt_cd)
    if persist:
        persist_account_fields(cano=ref.cano, acnt_prdt_cd=ref.acnt_prdt_cd)
    return ref

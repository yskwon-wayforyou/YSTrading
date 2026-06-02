"""Account selection helpers.

KIS OpenAPI does not provide a general-purpose "list my accounts" endpoint for
retail trading flows. For the "no manual input" UX, we therefore resolve known
accounts from encrypted user secrets first, then fall back to GUI settings.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class KisAccountRef:
    cano: str
    acnt_prdt_cd: str = "01"


def resolve_known_accounts(*, profile_kind: str) -> list[KisAccountRef]:
    """Resolve accounts for given profile ('paper' or 'live').

    Priority:
    1) Encrypted `secrets.enc` via `yst_credentials` (personal app path)
    2) GUI settings (single last-used account)
    """

    out: list[KisAccountRef] = []

    try:
        from yst_credentials import load_credentials

        creds = load_credentials()
        for cano in creds.accounts_for_profile(profile_kind):
            if len(cano) == 8 and cano.isdigit():
                out.append(KisAccountRef(cano=cano, acnt_prdt_cd="01"))
    except Exception:
        pass

    if not out:
        try:
            from gui_desktop.gui_settings import load_gui_settings

            gs = load_gui_settings()
            cano = (gs.account_cano or "").strip()
            prdt = (gs.account_acnt_prdt_cd or "01").strip() or "01"
            if len(cano) == 8 and cano.isdigit() and len(prdt) == 2 and prdt.isdigit():
                out.append(KisAccountRef(cano=cano, acnt_prdt_cd=prdt))
        except Exception:
            pass

    # de-dupe while preserving order
    seen: set[tuple[str, str]] = set()
    uniq: list[KisAccountRef] = []
    for a in out:
        key = (a.cano, a.acnt_prdt_cd)
        if key in seen:
            continue
        seen.add(key)
        uniq.append(a)
    return uniq


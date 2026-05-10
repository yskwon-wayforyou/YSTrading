"""CLI entry for ``kis-vault`` console script."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from cryptography.fernet import Fernet

from kis_core.kis_vault import KisVaultError, encrypt_vault_plaintext, load_kis_vault

_REPO = Path(__file__).resolve().parents[2]


def cmd_gen_key() -> int:
    print(Fernet.generate_key().decode())
    return 0


def _deep_merge(dst: dict, src: dict) -> None:
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            _deep_merge(dst[k], v)  # type: ignore[arg-type]
        else:
            dst[k] = v


def cmd_encrypt(ns: argparse.Namespace) -> int:
    if not os.environ.get("AST_KIS_VAULT_KEY"):
        print("Set AST_KIS_VAULT_KEY first (`kis-vault gen-key`).", file=sys.stderr)
        return 1

    payload = json.loads(ns.input_path.expanduser().read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        print("JSON root must be an object.", file=sys.stderr)
        return 1

    outp = ns.output.expanduser()
    if ns.merge_existing and outp.is_file():
        try:
            old = load_kis_vault(outp)
        except KisVaultError:
            old = {}
        if not isinstance(old, dict):
            old = {}
        _deep_merge(old, payload)
        payload = old

    payload.setdefault("schema", 1)

    enc = encrypt_vault_plaintext(payload)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_bytes(enc)
    print(json.dumps({"ok": True, "bytes": len(enc), "path": str(outp.resolve())}, indent=2))
    return 0


def _mask_profile(block: object) -> object:
    if not isinstance(block, dict):
        return block
    out = dict(block)
    for name in ("app_key", "app_secret"):
        s = out.get(name)
        if isinstance(s, str) and len(s) > 6:
            out[name] = f"{s[:4]}…{s[-2:]}"
    return out


def cmd_decrypt_preview(ns: argparse.Namespace) -> int:
    doc = load_kis_vault(ns.vault.expanduser())
    preview: dict = {}
    for k, v in doc.items():
        if k in ("paper", "live"):
            preview[k] = _mask_profile(v)
        else:
            preview[k] = v
    print(json.dumps(preview, ensure_ascii=False, indent=2))
    return 0


def cmd_verify(ns: argparse.Namespace) -> int:
    doc = load_kis_vault(ns.vault.expanduser())
    errs: list[str] = []
    for kind in ("paper", "live"):
        if kind not in doc:
            errs.append(f"missing '{kind}'")
            continue
        bk = doc[kind]
        if not isinstance(bk, dict):
            errs.append(f"{kind} must be object")
            continue
        if not str(bk.get("app_key", "")).strip():
            errs.append(f"{kind}.app_key empty")
        if not str(bk.get("app_secret", "")).strip():
            errs.append(f"{kind}.app_secret empty")
    if errs:
        print(json.dumps({"ok": False, "errors": errs}, indent=2))
        return 2
    print(json.dumps({"ok": True, "profiles": ["paper", "live"]}, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="KIS credential vault tool")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("gen-key", help="Print a new Fernet key (never commit).")

    e = sub.add_parser("encrypt", help="Encrypt JSON (requires AST_KIS_VAULT_KEY)")
    e.add_argument("--input", type=Path, dest="input_path", required=True)
    e.add_argument(
        "--output",
        type=Path,
        default=_REPO / "credentials" / "kis_vault.enc",
    )
    e.add_argument(
        "--merge-existing",
        action="store_true",
        help="Merge into existing vault on disk.",
    )

    d = sub.add_parser("decrypt-preview", help="Decrypt → masked JSON")
    d.add_argument("--vault", type=Path, default=_REPO / "credentials" / "kis_vault.enc")

    v = sub.add_parser("verify", help="Validate paper/live blocks")
    v.add_argument("--vault", type=Path, default=_REPO / "credentials" / "kis_vault.enc")

    ns = p.parse_args(argv)

    if ns.cmd == "gen-key":
        return cmd_gen_key()
    if ns.cmd == "encrypt":
        return cmd_encrypt(ns)
    if ns.cmd == "decrypt-preview":
        if not os.environ.get("AST_KIS_VAULT_KEY"):
            print("Set AST_KIS_VAULT_KEY.", file=sys.stderr)
            return 1
        return cmd_decrypt_preview(ns)
    if ns.cmd == "verify":
        if not os.environ.get("AST_KIS_VAULT_KEY"):
            print("Set AST_KIS_VAULT_KEY.", file=sys.stderr)
            return 1
        return cmd_verify(ns)

    return 1


if __name__ == "__main__":
    raise SystemExit(main())

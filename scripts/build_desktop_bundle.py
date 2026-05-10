#!/usr/bin/env python3
"""Build PyInstaller GUI bundle(s) and place archives under ``dist/export/``."""

from __future__ import annotations

import argparse
import platform
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ROOT / "packages"
DIST = ROOT / "dist"
EXPORT = DIST / "export"
APP_BASE = "AutoStockTrader"


def _pyinstaller_argv() -> list[str]:
    return [
        str(PACKAGES / "gui_desktop" / "__main__.py"),
        "--name",
        APP_BASE,
        "--windowed",
        "--noconfirm",
        "--clean",
        "--paths",
        str(PACKAGES),
        "--osx-bundle-identifier",
        "org.auto-stock-trading.gui",
        "--collect-submodules",
        "kis_core",
        "--collect-submodules",
        "gui_desktop",
        "--collect-submodules",
        "event_store",
        "--collect-submodules",
        "addons",
        "--collect-submodules",
        "ml_pipeline",
        "--collect-submodules",
        "data_ingestion",
        "--hidden-import",
        "certifi",
        "--hidden-import",
        "httpx",
        "--hidden-import",
        "pydantic",
        "--hidden-import",
        "pydantic.deprecated",
        "--hidden-import",
        "eval_type_backport",
    ]


def _run_pyinstaller() -> None:
    cmd = [sys.executable, "-m", "PyInstaller", *_pyinstaller_argv()]
    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=ROOT, check=True)


def _zip_windows_onedir() -> Path | None:
    folder = DIST / APP_BASE
    exe = folder / f"{APP_BASE}.exe"
    if not exe.is_file():
        return None
    out = EXPORT / f"{APP_BASE}-Windows-amd64.zip"
    if out.exists():
        out.unlink()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in folder.rglob("*"):
            if p.is_file():
                arc = Path(APP_BASE) / p.relative_to(folder)
                z.write(p, str(arc).replace("\\", "/"))
    return out


def _zip_mac_app() -> Path | None:
    app = DIST / f"{APP_BASE}.app"
    if not app.is_dir():
        return None
    out = EXPORT / f"{APP_BASE}-macOS-bundle.zip"
    if out.exists():
        out.unlink()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in app.rglob("*"):
            if p.is_file():
                arc = Path(app.name) / p.relative_to(app)
                z.write(p, str(arc).replace("\\", "/"))
    return out


def _make_dmg_mac() -> Path | None:
    if platform.system() != "Darwin":
        return None
    app = DIST / f"{APP_BASE}.app"
    if not app.is_dir():
        return None
    EXPORT.mkdir(parents=True, exist_ok=True)
    dmg = EXPORT / f"{APP_BASE}-macOS.dmg"
    if dmg.exists():
        dmg.unlink()
    subprocess.run(
        [
            "hdiutil",
            "create",
            "-volname",
            "Auto Stock Trader",
            "-srcfolder",
            str(app),
            "-ov",
            "-format",
            "UDZO",
            str(dmg),
        ],
        check=True,
    )
    return dmg


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PyInstaller bundle + archive export")
    parser.add_argument(
        "--skip-dmg",
        action="store_true",
        help="Do not create .dmg on macOS (ZIP only).",
    )
    args = parser.parse_args(argv)

    if EXPORT.exists():
        shutil.rmtree(EXPORT)
    EXPORT.mkdir(parents=True, exist_ok=True)

    _run_pyinstaller()

    system = platform.system()
    if system == "Windows":
        zipped = _zip_windows_onedir()
        print("exported:", zipped)
    elif system == "Darwin":
        zipped = _zip_mac_app()
        print("exported zip:", zipped)
        if not args.skip_dmg:
            dmg = _make_dmg_mac()
            print("exported dmg:", dmg)
    else:
        print(
            "PyInstaller ran; create Windows/macOS archives on the matching OS CI runner.",
            file=sys.stderr,
        )
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

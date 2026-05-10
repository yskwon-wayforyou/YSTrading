#!/usr/bin/env python3
"""Generate release history markdown from git commits since the last semver tag (or full history)."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


def _run(cmd: list[str], *, check: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def read_project_version(pyproject: Path) -> str:
    text = pyproject.read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    if not m:
        raise ValueError('project.version = "..." not found in pyproject.toml')
    return m.group(1)


def tag_exists(version: str) -> bool:
    p = _run(["git", "tag", "-l", f"v{version}"])
    return bool(p.stdout.strip())


def latest_semver_tag() -> str | None:
    p = _run(["git", "tag", "--list", "v*", "--sort=-v:refname"])
    for t in p.stdout.splitlines():
        t = t.strip()
        if re.match(r"^v\d+\.\d+\.\d+$", t):
            return t
    return None


def root_commit() -> str | None:
    p = _run(["git", "rev-list", "--max-parents=0", "HEAD"])
    out = p.stdout.strip().splitlines()
    return out[0] if out else None


def commit_messages(since_exclusive: str | None) -> list[str]:
    cmd = ["git", "log", "--no-merges", "--pretty=format:%h %s"]
    if since_exclusive:
        cmd.insert(1, f"{since_exclusive}..HEAD")
    p = _run(cmd)
    if p.returncode != 0:
        return []
    return [ln for ln in p.stdout.strip().splitlines() if ln.strip()]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build release notes Markdown for GitHub Releases")
    ap.add_argument(
        "--pyproject",
        type=Path,
        default=Path("pyproject.toml"),
        help="path to pyproject.toml (project.version)",
    )
    ap.add_argument(
        "--since",
        default=None,
        help="git revision range start (tag or SHA); default = newest vMAJOR.MINOR.PATCH tag",
    )
    ap.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="write file instead of stdout",
    )
    args = ap.parse_args(argv)

    if not args.pyproject.is_file():
        print("missing pyproject.toml — run from repository root", file=sys.stderr)
        return 1

    ver = read_project_version(args.pyproject)

    since_ref = args.since
    history_label = ""
    if since_ref is None:
        tag = latest_semver_tag()
        if tag:
            since_ref = tag
            history_label = tag
        else:
            # ROOT..HEAD omits the root commit; for "since last tag absent" include full reachable history.
            since_ref = None
            root = root_commit()
            history_label = f"{root[:7]}… (repository start)" if root else "full history"

    commits = commit_messages(since_ref)
    if since_ref is None:
        range_desc = (
            "**Release history**: all commits reachable from `HEAD` "
            f"(no prior `v*.*.*` tag; baseline `{history_label}`)."
        )
    else:
        range_desc = f"**Release history**: `{since_ref}`..`HEAD`."

    lines: list[str] = [
        f"## auto-stock-trading v{ver}",
        "",
        range_desc,
        "",
    ]
    if not commits:
        lines.append("(no commits in range — bump-only or tag refresh)")
        lines.append("")
    else:
        lines.append("### Changes")
        for c in commits:
            lines.append(f"- {c}")
        lines.append("")

    lines.extend(
        [
            "### Verification",
            "- `make lint` · `make test`",
            '- `pip install -e ".[dev,ml,gui]"` then ML smoke (see CI `ml-smoke` job)',
            "- `python -m build` (sdist · wheel)",
            "",
        ]
    )

    body = "\n".join(lines)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(body, encoding="utf-8")
    else:
        print(body)

    if tag_exists(ver):
        print(
            f"\n⚠ WARNING: tag v{ver} already exists — bump project.version in pyproject.toml before releasing.\n",
            file=sys.stderr,
        )
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

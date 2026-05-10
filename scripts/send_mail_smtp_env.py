#!/usr/bin/env python3
"""SMTP로 메일 발송(Gmail 앱 비밀번호). 자격증명은 환경 변수만 사용하고 채팅·로그에 출력하지 않는다."""

from __future__ import annotations

import argparse
import os
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _load_dotenv_if_needed(path: Path) -> None:
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        if not key or key in os.environ:
            continue
        val = val.strip()
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        os.environ[key] = val


def resolve_smtp_credentials() -> tuple[str, str]:
    user = (
        os.environ.get("AST_SMTP_GMAIL")
        or os.environ.get("GMAIL_USER")
        or os.environ.get("SMTP_USER")
        or os.environ.get("EMAIL")
        or ""
    ).strip()
    password = (
        os.environ.get("AST_SMTP_APP_PASSWORD")
        or os.environ.get("GMAIL_APP_PASSWORD")
        or os.environ.get("HIMALAYA_APP_PASSWORD")
        or os.environ.get("SMTP_PASS")
        or os.environ.get("SMTP_PASSWORD")
        or ""
    ).strip()
    return user, password


def send_via_gmail(
    *,
    to_addrs: list[str],
    subject: str,
    body: str,
    attaches: list[Path],
) -> None:
    _load_dotenv_if_needed(_repo_root() / ".env")
    user, password = resolve_smtp_credentials()
    if not user or not password:
        raise SystemExit(
            "SMTP 자격증명이 비어 있습니다. 다음 중 하나를 설정하세요:\n"
            "  우선: AST_SMTP_GMAIL + AST_SMTP_APP_PASSWORD\n"
            "  대체: GMAIL_USER + GMAIL_APP_PASSWORD, 또는 SMTP_USER + SMTP_PASS\n"
            "프로젝트 루트의 .env에 두면 본 스크립트가 읽습니다(키가 이미 export 된 경우 제외)."
        )

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = ", ".join(to_addrs)
    msg.set_content(body)
    for path in attaches:
        data = path.read_bytes()
        maintype = "application"
        subtype = "octet-stream"
        if path.suffix.lower() == ".zip":
            subtype = "zip"
        msg.add_attachment(
            data,
            maintype=maintype,
            subtype=subtype,
            filename=path.name,
        )

    ctx = ssl.create_default_context()
    host = os.environ.get("AST_SMTP_HOST", "smtp.gmail.com").strip() or "smtp.gmail.com"
    port_s = os.environ.get("AST_SMTP_PORT", "587").strip() or "587"
    port = int(port_s)
    if port == 465:
        with smtplib.SMTP_SSL(host, port, context=ctx) as smtp:
            smtp.login(user, password)
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=60) as smtp:
            smtp.starttls(context=ctx)
            smtp.login(user, password)
            smtp.send_message(msg)


def main() -> int:
    parser = argparse.ArgumentParser(description="Gmail-compatible SMTP sending using env credentials.")
    parser.add_argument("--require-env", action="store_true", help="종료 코드 0 만 자격증명이 있을 때.")
    parser.add_argument("--check-env", action="store_true", help="--require-env 와 동일(호환용).")
    parser.add_argument("--to", action="append", dest="to_addrs", metavar="ADDR", help="수신 주소(복수 허용)")
    parser.add_argument("--subject", default="", help="제목")
    parser.add_argument("--body", default="", help="본문")
    parser.add_argument("--attach", action="append", dest="attach", metavar="PATH", help="첨부(복수)")
    args = parser.parse_args()

    _load_dotenv_if_needed(_repo_root() / ".env")
    user, pw = resolve_smtp_credentials()

    if args.require_env or args.check_env:
        return 0 if user and pw else 2

    if not args.to_addrs:
        parser.error("--to ADDR 가 필요합니다")
    attaches = [Path(p).expanduser().resolve() for p in (args.attach or [])]
    for p in attaches:
        if not p.is_file():
            raise SystemExit(f"첨부 파일 없음: {p}")

    send_via_gmail(to_addrs=args.to_addrs, subject=args.subject, body=args.body, attaches=attaches)
    print("SMTP 전송 완료")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

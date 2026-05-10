#!/usr/bin/env bash
# APK zip을 Gmail SMTP(AST_SMTP_* 등 환경 변수)로 발송합니다.
# .env 또는 셸 export 로 자격증명을 제공하세요 (.env는 send_mail_smtp_env.py 가 읽음).

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ZIP="${1:-}"
TO="${2:-7yskwon@gmail.com}"

if [[ -z "$ZIP" ]] || [[ ! -f "$ZIP" ]]; then
  echo "Usage: $0 /path/to/AutoStockTrader-android-debug.apk.zip [recipient@email]" >&2
  exit 1
fi

if ! python3 "$REPO/scripts/send_mail_smtp_env.py" --check-env; then
  echo "환경 변수가 없습니다. 다음을 설정하거나 $REPO/.env 에 추가하세요:" >&2
  echo "  AST_SMTP_GMAIL, AST_SMTP_APP_PASSWORD" >&2
  echo "  (대체: GMAIL_USER+GMAIL_APP_PASSWORD, HIMALAYA_APP_PASSWORD 등 — send_mail_smtp_env.py 주석 참고)" >&2
  echo "Himalaya CLI만 쓰려면: brew install himalaya && $REPO/scripts/setup_himalaya_gmail.sh" >&2
  exit 2
fi

python3 "$REPO/scripts/send_mail_smtp_env.py" \
  --to "$TO" \
  --subject "AutoStockTrader Android debug APK (zip)" \
  --body "첨부: CI debug APK(zip)입니다." \
  --attach "$ZIP"

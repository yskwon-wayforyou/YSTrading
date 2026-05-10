#!/usr/bin/env bash
# APK zip을 Gmail SMTP로 발송. morning-digest 와 동일한 GOOGLE_EMAIL / GOOGLE_APP_PASSWORD 사용 가능.
# 수신자 생략 시 AST_ANDROID_ZIP_MAIL_TO → 없으면 발신 계정(동일 Gmail)으로 전송.

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ZIP="${1:-}"
TO_ARGS=()
if [[ -n "${2:-}" ]]; then
  TO_ARGS=(--to "$2")
fi

if [[ -z "$ZIP" ]] || [[ ! -f "$ZIP" ]]; then
  echo "Usage: $0 /path/to/AutoStockTrader-android-debug.apk.zip [recipient@email]" >&2
  echo "  recipient 생략 시 .env 의 AST_ANDROID_ZIP_MAIL_TO 또는 GOOGLE_EMAIL/AST_SMTP_GMAIL 로 수신." >&2
  exit 1
fi

if ! python3 "$REPO/scripts/send_mail_smtp_env.py" --check-env; then
  echo "환경 변수가 없습니다. morning-digest 와 같이 $REPO/.env 에 다음을 두세요:" >&2
  echo "  GOOGLE_EMAIL, GOOGLE_APP_PASSWORD" >&2
  echo "또는 AST_SMTP_GMAIL, AST_SMTP_APP_PASSWORD (기타 대체는 send_mail_smtp_env.py 참고)" >&2
  echo "Himalaya: brew install himalaya && $REPO/scripts/setup_himalaya_gmail.sh" >&2
  exit 2
fi

python3 "$REPO/scripts/send_mail_smtp_env.py" \
  "${TO_ARGS[@]}" \
  --subject "AutoStockTrader Android debug APK (zip)" \
  --body "첨부: CI debug APK(zip)입니다." \
  --attach "$ZIP"

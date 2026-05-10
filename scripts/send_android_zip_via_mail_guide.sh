#!/usr/bin/env bash
# APK zip(GitHub Actions 아티팩트 `AutoStockTrader-android-debug-apk.zip`)을 메일로 보내는 방법 예시.
# Cursor 에이전트는 사용자 SMTP 에 접속하지 않습니다 — 로컬에서 실행할 것.

set -euo pipefail
ZIP="${1:-}"
TO="${2:-7yskwon@gmail.com}"

if [[ -z "$ZIP" ]] || [[ ! -f "$ZIP" ]]; then
  echo "Usage: $0 /path/to/AutoStockTrader-android-debug.apk.zip [recipient@email]"
  exit 1
fi

echo "예시(macOS Mail.app 수동 첨부): open -a Mail"
echo "또는 (mail 명령이 설정된 경우):"
echo "  echo \"See attached APK zip\" | mail -s \"AutoStockTrader APK\" -a \"$ZIP\" \"$TO\""
exit 0

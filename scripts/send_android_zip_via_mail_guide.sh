#!/usr/bin/env bash
# APK zip 메일 발송 — 실제 전송은 send_android_zip_email.sh 로 위임합니다.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec "$ROOT/scripts/send_android_zip_email.sh" "$@"

# ADR-001: Android 동기 — SyncHub on macOS

| 상태 | Accepted (Phase 6) |
|------|---------------------|
| 날짜 | 2026-06-01 |

## Context

Android에서 macOS와 동등 기능·AI 승인 필요. KIS 키를 모바일에 두고 싶지 않음.

## Decision

Android WebView → LAN `ast_mobile` SyncHub → macOS `trading_modes`/`kis_core`.

## Options considered

1. **독립 Android KIS** — 기각(키 분산)
2. **SyncHub (채택)**
3. **클라우드 릴레이** — 기각(프라이버시)

## Consequences

- 맥북 오프라인 시 Android 제한 모드
- 페어링·토큰 보안 구현 필요

## Links

- UC-010, [architecture/deployment.md](../architecture/deployment.md)

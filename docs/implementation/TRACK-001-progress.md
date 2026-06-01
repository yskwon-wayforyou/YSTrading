# TRACK-001 — 구현 진행 체크리스트

| 항목 | 내용 |
|------|------|
| TraceID | TRACK-001 |
| 버전 | 0.2 |
| 계획 | [PLAN-001-implementation-schedule.md](PLAN-001-implementation-schedule.md) |
| **갱신 방법** | 구현 착수·완료 시 **본 파일만** 상태·날짜·비고·커밋 갱신 |

## 상태 값

| 상태 | 의미 |
|------|------|
| `todo` | 미착수 |
| `in_progress` | 작업 중 |
| `blocked` | 막힘 (비고에 이유) |
| `done` | 구현·테스트 완료 |
| `verified` | CI·시나리오 통과 확인 |

---

## 요약 대시보드

| 마일스톤 | 목표일 | 완료 | 진행 | blocked | todo |
|----------|--------|------|------|---------|------|
| M0 | 2026-06-09 | 5 | 0 | 0 | 0 |
| M1 | 2026-06-30 | 6 | 1 | 0 | 0 |
| M2 | 2026-07-21 | 2 | 0 | 0 | 3 |
| M3 | 2026-08-11 | 0 | 0 | 0 | 7 |

*2026-06-02 야간 자동 진행 갱신.*

---

## Phase 0 — M0

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P0-01 | pyproject·pytest | done | 2026-06-02 | 2026-06-02 | main | unit 157+ | 병합 pyproject |
| P0-02 | yst_logging | done | 2026-06-02 | 2026-06-02 | main | NBDE | gui main 연동 |
| P0-03 | config·defaults | done | 2026-06-02 | 2026-06-02 | main | yst_config | allow_paper_live_api |
| P0-04 | GHA ci.yml | done | 2026-06-02 | 2026-06-02 | main | CI | scenario smoke 추가 |
| P0-05 | tests/·scenario HTML | done | 2026-06-02 | 2026-06-02 | main | TST-002 | |

---

## Phase 1 — M1

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P1-01 | kis OAuth·REST | done | — | — | main | unit | 기존 kis_core |
| P1-02 | CircuitBreaker | done | 2026-06-02 | 2026-06-02 | main | NBDE | kis_core/circuit_breaker |
| P1-03 | WS 폴백 | in_progress | | | | | ws_optional 플레이스홀더 |
| P1-04 | EventStore | done | — | — | main | unit | sqlite_store |
| P1-05 | RiskGuard | done | 2026-06-02 | 2026-06-02 | main | NBDE | RG-06~09 |
| P1-06 | OrderService 멱등 | done | 2026-06-02 | 2026-06-02 | main | integration | RG-08+OrderService |
| P1-07 | MarketSnapshotCache | done | 2026-06-02 | 2026-06-02 | main | NBDE | market_cache.py |

---

## Phase 2 — M2

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P2-01 | yst_ui shell·mode rail | done | — | — | main | gui MainShell | |
| P2-02 | 프로필 paper/live | done | — | — | main | UC-001 | |
| P2-03 | SCR-ORDER | in_progress | | | | | trading_quick_panel |
| P2-04 | SCR-HOME | todo | | | | | |
| P2-05 | TierFooter | todo | | | | | |

---

## 변경 이력

| 날짜 | 내용 |
|------|------|
| 2026-06-02 | v0.2 — YSTrading main 병합, M0·M1(대부분) 반영 |
| 2026-06-02 | v0.1 — 전 태스크 todo |

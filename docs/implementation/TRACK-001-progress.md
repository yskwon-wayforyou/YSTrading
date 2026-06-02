# TRACK-001 — 구현 진행 체크리스트

| 항목 | 내용 |
|------|------|
| TraceID | TRACK-001 |
| 버전 | 0.3 |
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
| M1 | 2026-06-30 | 7 | 0 | 0 | 0 |
| M2 | 2026-07-21 | 5 | 0 | 0 | 0 |

*2026-06-02 ABC 통합(A UC-002, B QuotePort/WS, C UC-006) 갱신.*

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
| P1-03 | WS 폴백 | verified | 2026-06-02 | 2026-06-02 | cursor/implement-m1-through-m5-2fd9 | NBDE | KisQuotePort+TierFooter |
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
| P2-03 | SCR-ORDER | verified | 2026-06-02 | 2026-06-02 | cursor/implement-m1-through-m5-2fd9 | UC-002 scenario | OrderViewModel+orchestrator |
| P2-04 | SCR-HOME | verified | 2026-06-02 | 2026-06-02 | main | UC-003 scenario | DashboardPanel + report |
| P2-05 | TierFooter | verified | 2026-06-02 | 2026-06-02 | cursor/implement-m1-through-m5-2fd9 | unit+gui | statusBar TierFooter |

---

## Phase 2 — UC-006 (M2 확장)

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P2-06 | ApprovalGate GUI | verified | 2026-06-02 | 2026-06-02 | cursor/implement-m1-through-m5-2fd9 | UC-006 scenario | ApprovalQueueWidget |

---

## Phase 3 — M3

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P3-01 | Tier0 ETL | in_progress | 2026-06-02 | | main | NBDE | persist_bars_1d, parquet/csv |
| P3-02 | Tier1 ETL | in_progress | 2026-06-02 | | main | NBDE | fill_minute_gaps |
| P3-03 | DART/RSS | in_progress | 2026-06-02 | | main | NBDE | dart_adapter stub + rules |
| P3-04 | CrossmodalJoiner | todo | | | | | |
| P3-05 | Daytrade | todo | | | | | |
| P3-06 | Longterm | todo | | | | | |
| P3-07 | features_alpha | todo | | | | | |

---

## 변경 이력

| 날짜 | 내용 |
|------|------|
| 2026-06-02 | v0.3 — A/B/C: UC-002 orchestrator, QuotePort+TierFooter, UC-006 approval UI |
| 2026-06-02 | v0.2 — YSTrading main 병합, M0·M1(대부분) 반영 |
| 2026-06-02 | v0.1 — 전 태스크 todo |

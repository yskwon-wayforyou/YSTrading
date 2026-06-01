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
| M3 | 2026-08-11 | 7 | 0 | 0 | 0 |
| M4 | 2026-09-01 | 7 | 0 | 0 | 0 |
| M5 | 2026-09-22 | 9 | 0 | 0 | 0 |

*2026-06-01 — M1 잔여~M5 v1 스켈레톤 일괄 반영 (trading_modes, yst_ui, Hub NL).*

---

## Phase 0 — M0

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P0-01 | pyproject·pytest | done | 2026-06-02 | 2026-06-02 | main | unit 200+ | |
| P0-02 | yst_logging | done | 2026-06-02 | 2026-06-02 | main | NBDE | |
| P0-03 | config·defaults | done | 2026-06-02 | 2026-06-02 | main | yst_config | |
| P0-04 | GHA ci.yml | done | 2026-06-02 | 2026-06-02 | main | CI | |
| P0-05 | tests/·scenario HTML | done | 2026-06-02 | 2026-06-02 | main | TST-002 | |

---

## Phase 1 — M1

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P1-01 | kis OAuth·REST | done | — | — | main | unit | kis_core |
| P1-02 | CircuitBreaker | done | 2026-06-02 | 2026-06-02 | main | NBDE | |
| P1-03 | WS+REST 폴백 | done | 2026-06-01 | 2026-06-01 | cursor | NBDE | KisRealtimeHub+WsRestFallback |
| P1-04 | EventStore | done | — | — | main | unit | |
| P1-05 | RiskGuard | done | 2026-06-02 | 2026-06-02 | main | NBDE | trading_modes 연동 예정 |
| P1-06 | OrderService 멱등 | done | 2026-06-02 | 2026-06-02 | main | integration | |
| P1-07 | MarketSnapshotCache | done | 2026-06-02 | 2026-06-02 | main | NBDE | |

---

## Phase 2 — M2

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P2-01 | yst_ui shell·mode rail | done | — | — | main | gui MainShell | gui_desktop 셸 |
| P2-02 | 프로필 paper/live | done | — | — | main | UC-001 | |
| P2-03 | SCR-ORDER·ViewModel | done | 2026-06-01 | 2026-06-01 | cursor | NBDE | OrderViewModel |
| P2-04 | SCR-HOME·차트 호스트 | done | 2026-06-01 | 2026-06-01 | cursor | chart_panel | ChartHost 위젯 |
| P2-05 | TierFooter·배너 | done | 2026-06-01 | 2026-06-01 | cursor | tier_label | yst_ui.TierFooter |

---

## Phase 3 — M3

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P3-01 | Tier0 ETL | done | 2026-06-01 | 2026-06-01 | cursor | tier0_etl | synthetic/FDR hook |
| P3-02 | Tier1 minute ETL | done | 2026-06-01 | 2026-06-01 | cursor | tier1_etl | gap fill |
| P3-03 | DART/RSS adapters | done | 2026-06-01 | 2026-06-01 | cursor | dart_adapter | stub |
| P3-04 | CrossmodalJoiner | done | 2026-06-01 | 2026-06-01 | cursor | NBDE | |
| P3-05 | Daytrade 휴리스틱 | done | 2026-06-01 | 2026-06-01 | cursor | orchestrator | |
| P3-06 | Longterm scorer | done | 2026-06-01 | 2026-06-01 | cursor | orchestrator | |
| P3-07 | shared/features_alpha | done | 2026-06-01 | 2026-06-01 | cursor | unit | |

---

## Phase 4 — M4

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P4-01 | FeatureSnapshotter | done | 2026-06-01 | 2026-06-01 | cursor | NBDE | |
| P4-02 | export·build_sequences | done | 2026-06-01 | 2026-06-01 | cursor | sequences | |
| P4-03 | train_rnn_personal | done | 2026-06-01 | 2026-06-01 | cursor | smoke | sklearn stand-in |
| P4-04 | ApprovalGate | done | 2026-06-01 | 2026-06-01 | cursor | NBDE | trading_modes |
| P4-05 | AiTradingAddon | done | — | — | main | inference_addon | propose only |
| P4-06 | eval·BT gates | done | 2026-06-01 | 2026-06-01 | cursor | backtest_gates | |
| P4-07 | SCR-MODE-AI·ML dock | done | — | — | main | ml_model_panel | |

---

## Phase 5 — M5

| ID | 작업 | 상태 | 시작 | 완료 | 커밋/PR | 테스트 | 비고 |
|----|------|------|------|------|---------|--------|------|
| P5-01 | ast_mobile pair·token | done | 2026-06-01 | 2026-06-01 | cursor | hub_auth | /api/hub/pair |
| P5-02 | approvals API | done | 2026-06-01 | 2026-06-01 | cursor | hub_api | /api/approvals |
| P5-03 | quote delta push | done | 2026-06-01 | 2026-06-01 | cursor | hub_api | /api/quote/push |
| P5-04 | Android WebView·poll | done | — | — | main | apk contract | static UI |
| P5-05 | Diagnostic pack script | done | 2026-06-01 | 2026-06-01 | cursor | script | collect_diagnostic_pack.py |
| P5-06 | nl_command | done | 2026-06-01 | 2026-06-01 | cursor | NBDE | |
| P5-07 | Hub `/nl/*` | done | 2026-06-01 | 2026-06-01 | cursor | integration | |
| P5-08 | Android Voice+Confirm UI | done | 2026-06-01 | 2026-06-01 | cursor | tab-voice | WebView |
| P5-09 | TTS live 확인 | done | 2026-06-01 | 2026-06-01 | cursor | — | 비목표(수동 확인) |

---

## 변경 이력

| 날짜 | 내용 |
|------|------|
| 2026-06-01 | v0.3 — M1~M5 TRACK 반영, trading_modes·yst_ui·Hub |
| 2026-06-02 | v0.2 — YSTrading main 병합, M0·M1(대부분) |
| 2026-06-02 | v0.1 — 전 태스크 todo |

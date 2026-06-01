# 통합 설계 허브 — YSTrading

| 워크플로 진행 | Phase 1~6 **완료** · Phase 7~8 **피드백 대기** |
|---------------|-----------------------------------------------|
| 방법론 | [sw-design template workflow](../../sw-design-and-implementation-template/.cursor/rules/design-principles/workflow.md) |
| 레거시 요구 | [doc/](../doc/) (01, 02, 11, 12, …) |

---

## 산출물 색인

| Phase | 산출물 | 경로 | 상태 |
|-------|--------|------|------|
| 1 | 시스템 정의 | [system.md](system.md) | 있음 |
| 1 | 비즈니스 | [business.md](business.md) | 있음 |
| 2 | UC 목록 | [usecases.md](usecases.md) | 있음 |
| 2 | UC 상세 ×12 | [usecase/](usecase/) | 있음 |
| 3 | 도메인 통합 | [domain/model.md](domain/model.md) | 있음 |
| 3 | UC 도메인 | [domain/UC-004](domain/UC-004-daytrade-domain.md), [UC-006](domain/UC-006-ai-domain.md) | 부분 |
| 4 | 품질 시나리오 | [quality/scenarios.md](quality/scenarios.md) | 있음 |
| 4 | QS 상세 | [quality/QS-001](quality/QS-001-realtime-market-data.md), [QS-004](quality/QS-004-ai-approval-gate.md) | 부분 |
| 4 | 평가 | [quality/evaluations.md](quality/evaluations.md) | 있음 |
| 4 | 선정 품질 | [qualities.md](qualities.md) | 있음 |
| 4 | AI 품질 | [ai_quality_profile.md](ai_quality_profile.md) | 있음 |
| 4 | ASR | [asr.md](asr.md) | 있음 |
| 5 | 후보 목록 | [candidate/candidates.md](candidate/candidates.md) | 있음 |
| 5 | 후보 상세 | [candidate/](candidate/) | 있음 |
| 6 | 후보 평가 | [decision/evaluations.md](decision/evaluations.md) | 있음 |
| 6 | 결정 | [decision/decisions.md](decision/decisions.md) | 있음 |
| 6 | 배치 | [architecture/deployment.md](architecture/deployment.md) | 있음 |
| 6 | 모듈 | [architecture/module.md](architecture/module.md) | 있음 |
| 6 | ADR | [adr/](adr/) | 3건 |
| 7 | architecture.md | — | **예정** (피드백 후) |
| 8 | 평가 | — | **예정** |
| — | architect-overview.md | — | **예정** |

---

## 권장 읽기 순서

1. [system.md](system.md) → [business.md](business.md)
2. [usecases.md](usecases.md) → 관심 UC
3. [domain/model.md](domain/model.md)
4. [qualities.md](qualities.md) + [ai_quality_profile.md](ai_quality_profile.md)
5. [decision/decisions.md](decision/decisions.md)
6. [architecture/deployment.md](architecture/deployment.md) → [architecture/module.md](architecture/module.md)

---

## 피드백 요청 항목 (오너)

1. Android **SyncHub vs 독립 앱** 동의 여부
2. AI **승인 TTL**(기본 60s) 및 무승인 opt-in 허용 범위
3. 단타 패턴 v1 **휴리스틱**으로 시작해도 되는지
4. `trading_modes` 패키지 신설 리팩터 범위
5. Phase 7 통합 문서 작성 전 **누락 UC/화면**

---

## open-issues (미결)

| ID | 내용 |
|----|------|
| O-01 | SyncHub mTLS |
| O-02 | FCM 푸시 |
| O-03 | analytics 패키지 분리 여부 |

→ [decision/decisions.md](decision/decisions.md)

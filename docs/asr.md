# 아키텍처 유의 요구사항 (ASR)

| 버전 | 0.1 |

---

## ASR 목록

| ID | 요구 | 우선순위 | 검증 힌트 | 관련 UC/NFR |
|----|------|----------|-----------|-------------|
| **ASR-001** | 시세·주문 관련 UI 데이터는 **KIS Tier A** 우선; 표시 시 **수집 시각·Tier** 필수 | Must | UI 스냅샷 테스트; 배지 | UC-003, NFR 실시간 |
| **ASR-002** | `paper` 프로필이 실전 URL/키와 결합되면 **기동 거부** | Must | TC-P0-01 | UC-001, NFR-01 |
| **ASR-003** | `live` 주문은 **확인 UI + 감사 로그** | Must | TC-P0-06 | UC-002, UC-011 |
| **ASR-004** | AI 매매 기본: **승인 없이 주문 금지** | Must | 통합 테스트 mock | UC-006 |
| **ASR-005** | 승인 UI에 **근거 요약**(피처·패턴·신뢰도) 제공 | Should | 스냅샷·필드 존재 | UC-006 |
| **ASR-006** | Tier3 이벤트는 **PII 마스킹·append-only** | Must | event_store 테스트 | UC-007, UC-008 |
| **ASR-007** | RNN 학습은 **시간 기준 walk-forward**; 라벨 누수 방지 | Must | ml_pipeline 단위 테스트 | UC-007 |
| **ASR-008** | Android가 macOS **기능 집합 동등**(승인·조회·주문·모드) | Should | 계약 테스트·체크리스트 | UC-010 |
| **ASR-009** | Addon/AI는 `propose_action`만; 실행은 **OrderService+RiskGuard** | Must | addons 프로토콜 | UC-006 |
| **ASR-010** | ML·GUI 의존 분리; GUI는 아티팩트 **read-only** 로드 | Should | 패키지 import 그래프 | UC-007 |

---

## 우선순위 규칙

- **Must**: Phase 6 구조에 반드시 반영; 미충족 시 live/AI 릴리스 보류.
- **Should**: 로드맵 C/D; 문서화된 갭 허용.

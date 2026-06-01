# UC-006 — AI 자동 매매: 추론·승인·실행

| 모드 | `MODE_AI` |
| 우선순위 | P1 |

## 목적

개인화 RNN이 매매 타이밍을 제안하고, **매수·매도 직전** 사용자 승인을 받은 뒤에만 주문을 실행한다. 근거 정보를 함께 제공한다.

## 사전 조건

- 배포된 RNN 아티팩트 존재 (`artifacts/models/rnn_personal/...`).
- UC-001 연결; AI 정책: `approval_required=true` (기본).

## 기본 흐름

1. `AiTradingAddon` 이 주기(예: 1분) 또는 이벤트(시세 갱신)마다 피처 윈도우 구성.
2. `RnnInferenceEngine` → `action ∈ {BUY, SELL, HOLD}` + `confidence` + `attribution_vector`.
3. HOLD면 종료; BUY/SELL이면 `ApprovalRequest` 생성:
   - 종목, 수량 제안, 근거 요약, 차트 스냅샷 링크
4. **ApprovalGate** 가 데스크톱 모달 + Android 푸시(UC-010).
5. Investor: 승인 / 거부 / 5분 후 만료.
6. 승인 시 → RiskGuard(live) → OrderService.
7. EventStore: `ai_proposal`, `ai_approval`, `order_*`.

## 대안

**A1 — opt-in 무승인 (위험)**

- 설정 `ai_auto_without_approval=true` + live 시 **추가 서면 확인** + 일일 한도 강화.

**A2 — paper only 자동**

- live는 항상 승인; paper만 무승인 허용.

## 근거 패널 (ASR-005)

| 필드 | 설명 |
|------|------|
| 신뢰도 | softmax 확률 |
| 유사 과거 패턴 | Tier3 최근 k건 유사도 |
| 피처 기여 | 상위 3 피처 이름·값 |
| 데이터 시각 | 피처 스냅샷 UTC |

## 예외

- 모델 로드 실패 → AI 모드 비활성 배너
- 승인 TTL 만료 → `expired` 기록, 주문 없음

## 비기능

- ASR-004, ASR-005, ASR-009
- 승인 요청 → UI 표시 ≤ 2s (로컬); 푸시 ≤ 10s (네트워크)

## 추적

- [../doc/04-data-and-ml.md](../../doc/04-data-and-ml.md), Addon Host

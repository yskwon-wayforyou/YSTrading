# QS-004 — AI 승인 게이트

## 자극

AI 모드에서 RNN이 BUY 신호를 낸다.

## 응답

- ApprovalRequest PENDING 생성
- 60s 내 승인 UI/푸시
- 승인 전 OrderService 호출 **0**

## 허용 기대

- 무승인 주문 0건 (기본 정책)
- 근거 패널 필수 필드 4종 표시

## 측정

- 단위: ApprovalGate 상태머신
- E2E: mock Addon + spy OrderService

# UC-006 도메인 분석 — AI 자동·승인

## 컴포넌트 상호작용

```mermaid
sequenceDiagram
  participant Addon as AiTradingAddon
  participant FE as FeatureWindowBuilder
  participant RNN as RnnInferenceEngine
  participant Gate as ApprovalGate
  participant RG as RiskGuard
  participant OS as OrderService
  participant ES as EventStore

  Addon->>FE: build(symbol)
  FE->>RNN: infer(window)
  RNN-->>Addon: action, confidence, attribution
  alt BUY or SELL
    Addon->>Gate: create_request
    Gate->>ES: ai_proposal
    Gate-->>Investor: notify
    Investor->>Gate: approve
    Gate->>RG: evaluate
    RG->>OS: place_order
    OS->>ES: order_*
  end
```

## RationaleBundle

| 필드 | 소스 |
|------|------|
| top_features | attribution |
| similar_events | Tier3 k-NN |
| model_version | artifact meta |
| data_as_of | window end ts |

## 내부 동작 규칙

1. 동일 종목 PENDING 승인 중복 생성 금지.
2. HOLD 연속 N회 시 추론 주기 백오프(리소스).
3. paper에서 거부 라벨은 학습 가중치 0.5.

# 02 — 아키텍처

## 1. 논리 구성

```mermaid
flowchart TB
  subgraph ui [Desktop_GUI_PySide6]
    ManualTrading[Manual_Trading_Module]
    AddonHost[Addon_Host_Interface]
    Settings[Settings_Secrets_Profile]
  end
  subgraph core [Trading_Core_kis_core]
    KISAdapter[KIS_REST_Client]
    OrderSvc[Order_Query_Service]
    RiskGuard[RiskGuard]
  end
  subgraph data [Data_Layer]
    Tier1[Tier1_ETL_pykrx]
    EventStore[(EventStore_SQLite)]
    FeaturePipe[Feature_Builder_stub]
  end
  subgraph ml [ML_MLOps]
    OSSBridge[OSS_Dataset_Adapter_stub]
    TrainJobs[train_baseline_stub]
    Registry[artifacts_dir]
    InferAddon[Inference_Addon_stub]
  end
  ManualTrading --> OrderSvc
  AddonHost --> OrderSvc
  OrderSvc --> RiskGuard
  RiskGuard --> KISAdapter
  ManualTrading --> EventStore
  AddonHost --> EventStore
  Tier1 --> FeaturePipe
  EventStore --> FeaturePipe
  FeaturePipe --> OSSBridge --> TrainJobs
  TrainJobs --> Registry
  InferAddon -.-> AddonHost
```

## 2. 패키지 책임

| 패키지 | 책임 |
|--------|------|
| `kis_core` | KIS REST, OAuth, DTO, `paper`/`live` 프로필, 단위·계약 테스트 |
| `gui_desktop` | PySide6 UI, 설정, RiskGuard 트리거, 감사 로그 표시 |
| `data_ingestion` | Tier1 샘플 ETL, 메타데이터 |
| `ml_pipeline` | Dataset 인터페이스, 베이스라인 학습 스텁, (선택) FinRL/Qlib 연동 지점 |
| `addons` | `AddonHost` 프로토콜, no-op addon |

## 3. 단일 코드 경로·이중 설정

- HTTP 클라이언트는 **`KisProfile` (kind, base_url, app_key, app_secret, …)** 만 다르게 받는다.
- `kind=paper` 일 때 `base_url` 이 실거래 도메인이면 **검증 단계에서 예외** ([06](06-testing-strategy.md) P0).

## 4. Addon 확장점

- `TradingAddon` 프로토콜: `on_startup` / `on_shutdown` / `propose_action` (옵션).
- v1: 자동 주문 **기본 비활성**. 추론 addon은 **제안만** 하고 `OrderService` 호출은 GUI·정책이 제어.

## 5. 데이터 흐름 (학습)

- GUI·코어의 주문 이벤트 → `events` 테이블 (append-only) → export/피처 ([04](04-data-and-ml.md)).

## 6. 참고 문서

- KIS 연동: [03-kis-integration.md](03-kis-integration.md)
- CI/CD·릴리스 산출물: [05-ops-cicd-mlops.md](05-ops-cicd-mlops.md), [09-distribution-deliverables.md](09-distribution-deliverables.md)

# 04 — 데이터·ML

## 1. Tier 요약

| Tier | 원천 | 용도 |
|------|------|------|
| **Tier1** | pykrx 등 공개 시계열 OHLCV | 피처·베이스라인·시뮬 입력 |
| **Tier2** | 모의투자 API 스냅샷/로그 | 실계좌와 유사한 관측 분포 |
| **Tier3** | GUI 수동 주문 이벤트 | 행동 복제·오프라인 RL·감사 |

## 2. 이벤트 스키마 (Tier3, SQLite `events`)

필드 개념 (구현: `event_store` 패키지):

| 컬럼 | 타입 | 설명 |
|------|------|------|
| `id` | INTEGER PK | 자동 증가 |
| `ts_utc` | TEXT ISO8601 | 이벤트 시각 |
| `profile` | TEXT | `paper` / `live` |
| `event_type` | TEXT | `order_request`, `order_response`, `gui_note`, … |
| `payload_json` | TEXT | 마스킹된 JSON (주문 파라미터·응답 요약) |
| `correlation_id` | TEXT | UI·주문 추적용 UUID |

**PII**: 계좌번호 전체·원문 토큰은 저장하지 않거나 마스킹한다 ([07](07-security-and-uat.md)).

## 3. 라벨·보상 (초안)

- **Tier3 BC**: 사용자 클릭 시점의 상태 벡터(시세·보유) + 행동(매수/매도/수량) = 라벨.
- **RL**: 시뮬 환경 보상은 샤프·PnL·슬리피지 모델 등 별도 스펙으로 확정.

## 4. OSS 어댑터 경계

- `ml_pipeline.dataset.MarketDataset`: 학습 스크립트가 읽는 **추상 데이터셋**.
- 구현체: `ParquetDataset`(Tier1), `SqliteEventDataset`(Tier3) 스텁.
- FinRL/Qlib 직접 호출은 **`train_baseline.py` 등 진입점**에서만; GUI는 의존하지 않음.

## 5. 학습·검증 분리

- 시계열은 시간 기준 walk-forward. 이벤트는 사용자/기간 hold-out.

## 6. 모델 배포 (로드맵)

- `artifacts/models/{name}/{version}/` 에 메타데이터 JSON + 가중치(또는 스케일러).
- Addon **read-only** 추론: 주문 파라미터 제안만, 기본 OFF.

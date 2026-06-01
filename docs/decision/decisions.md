# 채택·기각 설계 결정 (Phase 6.2)

| 버전 | 0.1 |

---

## 채택

| ID | 결정 | ADR |
|----|------|-----|
| D-01 | Desktop 시세: **KIS WebSocket + REST 폴백** | — |
| D-02 | Android: **SyncHub on macOS** (WebView UI) | [adr/001-android-synchub.md](../adr/001-android-synchub.md) |
| D-03 | AI: **LSTM BC RNN** + Tier1/3 학습 | [adr/002-rnn-personal-model.md](../adr/002-rnn-personal-model.md) |
| D-04 | 모드 로직: **`trading_modes` 패키지** | [adr/003-trading-modes-package.md](../adr/003-trading-modes-package.md) |
| D-05 | AI 주문: **ApprovalGate 필수(기본)** | adr/002 부록 |
| D-06 | Addon: **propose only** → OrderService | 기존 doc/02 유지 |
| D-07 | 단타: **IntradayPatternAnalyzer** 휴리스틱 v1 | — |
| D-08 | 데이터: **DataSourceRegistry + Tier 배지** | — |

## 기각

| ID | 결정 | 사유 |
|----|------|------|
| X-01 | Android 독립 KIS 키 | 보안·동기 |
| X-02 | Transformer v1 | 데이터·설명 |
| X-03 | MSA 분리 | 규모 |
| X-04 | OPA 정책 엔진 | 복잡도 |
| X-05 | AI 무승인 live 기본 | ASR-004 위반 |

## 미결 (피드백 후)

| ID | 항목 |
|----|------|
| O-01 | SyncHub mTLS vs LAN token |
| O-02 | FCM vs 로컬 알림만 |
| O-03 | `analytics` vs `trading_modes` 하위 모듈명 |

**다음**: [architecture/deployment.md](../architecture/deployment.md), [architecture/module.md](../architecture/module.md)

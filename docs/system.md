# 시스템 정의 — YSTrading

| 항목 | 내용 |
|------|------|
| 문서 ID | SYS-AST-001 |
| 버전 | 0.1 (Phase 1 산출) |
| 상태 | 초안 — Phase 7~8·피드백 대기 |
| 근거 요구 | [../doc/01-requirements.md](../doc/01-requirements.md), [../doc/12-requirements-and-quality-attributes-ko.md](../doc/12-requirements-and-quality-attributes-ko.md), 사용자 확장 요구(2026-06) |

---

## 1. 시스템 목적

**YSTrading** 는 개인 투자자가 **한국투자증권(KIS) Open API** 및 **다양한 공개·준공개 시장 정보 원천**을 통해 국내 주식을 **쉽고 빠르게** 매매하고, **손익·이력·리스크**를 한곳에서 관리하며, **매매 모드(수동·단타·장기·AI 자동)** 에 따라 차별화된 의사결정 지원을 받는 **개인용 통합 트레이딩 플랫폼**이다.

핵심 가치 제안:

1. **HTS급 기본 기능** — 시세·차트·주문·잔고·체결·뉴스·손익 등 전형적 HTS 워크플로를 데스크톱(맥북)에서 제공한다.
2. **개인 최적화** — 관심종목·단축 주문·활동 기록·개인화 AI 등 범용 HTS 대비 **나만의** 투자 패턴을 반영한다.
3. **신뢰 가능한 정보** — Tier(출처·지연)를 명시하고, 실시간에 가까운 데이터는 **KIS REST/WebSocket**을 우선한다.
4. **안전한 실전** — 모의(`paper`)·실전(`live`) 단일 코드 경로, RiskGuard, AI 매매 시 **사전 승인**으로 오주문·무분별 자동화를 억제한다.

---

## 2. 시스템 경계

### 2.1 In-Scope (시스템 내부)

| 영역 | 포함 내용 |
|------|-----------|
| **클라이언트** | macOS 데스크톱 GUI(PySide6), Android 동등 기능 셸(WebView/동기 API) |
| **트레이딩 코어** | KIS OAuth·REST·(선택) WebSocket, 주문·조회·프로필 검증 |
| **매매 모드 엔진** | Manual, DayTrade(당일 패턴 제안), LongTerm(추천), AI-Auto(RNN 추론+승인 게이트) |
| **데이터 계층** | Tier1(공개 OHLCV), Tier2(모의 스냅샷), Tier3(사용자 이벤트), 외부 뉴스/공시 어댑터 |
| **ML** | RNN 기반 개인화 시퀀스 모델, 학습 파이프라인, 아티팩트 레지스트리, 추론 Addon |
| **이력·손익** | EventStore, 체결·주문 감사, PnL 집계(가능 범위), export |
| **보안·설정** | Fernet 볼트, 프로필·환경 설정, paper/live 시각 구분 |

### 2.2 Out-of-Scope (시스템 외부 — 연동만)

| 항목 | 비고 |
|------|------|
| KIS·KRX 백엔드 | REST/WebSocket 소비자 |
| 증권사 공식 HTS/MTS | 기능·지연 100% 패리티 **비보장** |
| 세무·법무·투자 자문 | 사용자 책임 |
| 타 증권사 API | v1은 KIS만; 어댑터 확장은 후속 ADR |
| 클라우드 호스팅 매매 엔진 | v1은 **로컬 우선**; Android는 데스크톱/동기 허브와 연동 |

### 2.3 경계 다이어그램

```mermaid
flowchart TB
  subgraph actors [Actors]
    Investor[개인_투자자]
    KIS[KIS_Open_API]
    ExtData[외부_시장정보_원천]
    Push[Android_Push_FCM_선택]
  end

  subgraph ast [AST_System]
    UI[Presentation_macOS_Android]
    Modes[Trading_Mode_Engine]
    Core[Trading_Core_kis_core]
    RG[RiskGuard_Approval_Gate]
    Data[Data_Tier1_2_3]
    ML[ML_RNN_Pipeline]
    Hist[History_PnL_EventStore]
  end

  Investor --> UI
  UI --> Modes
  Modes --> Core
  Core --> RG
  RG --> KIS
  Data --> ExtData
  Data --> KIS
  ML --> Data
  Modes --> ML
  Core --> Hist
  UI --> Push
```

---

## 3. 주요 액터

| 액터 | 역할 |
|------|------|
| **개인 투자자** | 설정·매매·승인·모드 전환·학습 데이터 생성(행동) |
| **KIS Open API** | 인증, 시세·주문·잔고·체결 |
| **공개 데이터 원천** | pykrx, DART 링크, 공개 지수/환율 폴링 등 ([doc/08](../doc/08-opensource-and-data-sources.md)) |
| **ML 운영자(동일인)** | 오프라인 학습·모델 배포·paper에서 검증 |
| **Android 알림 채널** | AI 승인 요청 푸시(선택 구현) |

---

## 4. 매매 모드 (시스템 관점)

| 모드 ID | 명칭 | 목적 | 자동 주문 |
|---------|------|------|-----------|
| `MODE_MANUAL` | 매뉴얼 | HTS형 직접 주문 | 사용자 명시 실행만 |
| `MODE_DAY` | 단타 | 당일 종목 등락 패턴 분석 → **매수·매도 타이밍 제안** | 제안만; 실행은 사용자(또는 정책에 따라 1클릭) |
| `MODE_LONG` | 장기 투자 | 다원 정보·패턴 기반 **종목 추천·관심목록 갱신** | 추천·알림; 주문은 사용자 확인 |
| `MODE_AI` | AI 자동 | RNN이 개인 패턴 학습 → 매매 타이밍 **제안·자동 실행(승인 후)** | 기본: **승인 게이트**; 무승인 자동은 명시 opt-in |

모드는 **상호 배타적이지 않음**: UI 탭/워크스페이스로 전환하며, 동시에 백그라운드 데이터 수집(Tier3)은 공통으로 동작한다.

---

## 5. 제약사항

| ID | 제약 | 영향 |
|----|------|------|
| C-01 | KIS API 약관·호출 한도 | 폴링 주기·배치 학습 분리 |
| C-02 | `paper`와 `live` URL/키 혼선 금지 | 기동 시 `ProfileMismatchError` |
| C-03 | CI에서 실계좌 자동 주문 금지 | live E2E는 수동 UAT만 |
| C-04 | 전용 HTS급 틱·지연 미보장 | Tier 배지·면책 문구 필수 |
| C-05 | 비밀은 로컬 볼트·환경변수 | 채팅·커밋·로그 마스킹 |
| C-06 | 교육·개인 참고 구현 | 면책·RiskGuard 강화 |
| C-07 | Android는 v1 **기능 패리티 목표**, 네이티브 HTS 성능 아님 | 동기 API·Web 셸 또는 원격 UI |

---

## 6. 가정

1. 사용자는 KIS Open API **모의·실전** 계정을 각각 발급받았다.
2. 맥북이 **주 실행 환경**이며, Android는 동일 계정·설정을 **동기화**하거나 원격 제어한다.
3. RNN v1은 **국내 현금 주식·일/분봉 시퀀스** 중심이며, 파생·해외는 후속 범위다.
4. AI 자동 매매의 **법적·약관적 자동주문 허용 여부**는 사용자가 KIS 약관을 확인한다.

---

## 7. 기존 구현과의 관계

| 패키지(현재) | 본 설계에서의 위치 |
|--------------|-------------------|
| `kis_core` | Trading Core |
| `gui_desktop` | macOS Presentation + Manual/HTS UI |
| `event_store` | Tier3·감사·학습 라벨 |
| `ml_pipeline` | RNN 학습·추론 확장 대상 |
| `addons` | 모드별 Inference/Policy Addon |
| `ast_mobile` / Android packaging | Android Presentation |

레거시 `doc/` 는 **요구·운영·테스트 상세**; 본 `docs/` 는 **구조 설계 워크플로** 산출물이다. 상호 링크로 추적한다.

---

## 8. Phase 1 체크포인트

- [x] 목적·범위·액터·제약 정의
- [x] 매매 모드 4종 시스템 관점 정의
- [ ] `business.md`와 목표·드라이버 정합 (동일 Phase)

**다음**: Phase 2 `usecases.md` — 기능 시나리오 상세화.

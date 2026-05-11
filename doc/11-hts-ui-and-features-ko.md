# 11 — HTS급 수동 매매 UI·기능 설계 (KIS Open API 범위)

> **문서 역할**: 메뉴·화면 러프(와이어)·데이터 Tier(A/B/C) 매핑·설정 네임스페이스 초안. 구현은 단계(Phase)별로 `doc/01`, `doc/03`, `doc/06`과 함께 갱신한다.

에이전트 순서·IA·시각 스펙·테스트 매트릭스는 각각 [AGENTS-ORCHESTRATION-ko.md](AGENTS-ORCHESTRATION-ko.md), [25-shinhan-ref-hts-ia-requirements-ko.md](25-shinhan-ref-hts-ia-requirements-ko.md), [26-ui-visual-spec-modern-fintech-ko.md](26-ui-visual-spec-modern-fintech-ko.md), [27-test-matrix-hts-features-ko.md](27-test-matrix-hts-features-ko.md)를 본다.

## 1. 범위·면책

- 본 앱은 증권사 **전용 HTS와 기능·지연·실시간 성능을 100% 보장하지 않는다.**
- 기능은 **Tier_A (KIS REST)**, **Tier_B (KIS WebSocket, 선택)**, **Tier_C (OSS·로컬 데이터, 차트·분석 보조)** 로 구분하고, UI에는 **데이터 출처 배지**를 둔다.
- 실전 주문·연동은 [07-security-and-uat.md](07-security-and-uat.md) 및 [10-operational-notes-ko.md](10-operational-notes-ko.md)를 따른다.

## 2. 메뉴 트리 (1차 구현 정렬)

```text
파일(F)
  ├── 연결 테스트 (토큰)          [Tier_A · 구현: Quick 패널 동일]
  └── 종료

화면(V)  [탭형 셸 전용 · doc/25 IA 정렬]
  ├── 현황 / 종목·시세 / 차트 / 매매·주문 / 뉴스·공시 / 거래·손익 / 매매 고도화

환경(O)
  ├── 설정… (자격·시작 프로필·볼트) [기존 SettingsDialog]
  ├── HTS 환경… (검색·트리 설정)   [schema≥3 · 레이아웃·WS 플래그 등]
  └── 데이터 출처 표시 (항상 켜기 권장)

종목(E)
  ├── 빠른 코드 입력 (공용 심볼)   [Quick·시세·차트와 공유]
  └── 관심 그룹 (파일/JSON)       [후속]

시세(Q)
  └── 시세 요약 패널               [Tier_A REST 조회 · TR은 포털 대조]

차트(H)
  └── 캔들 (OHLC)                  [Tier_C · seed_closes/ETL · 지연 명시]

매매(O)
  ├── 주문 (현금 한정가)           [Tier_A · 확장: 정정·취소·미체결 TR 연동 시]
  └── … (미체결·당일내역)         [후속 TR]

계좌(A)
  └── 통합 잔고                     [Tier_A]

내역(L)
  ├── 감사 로그                     [EventStore]
  └── JSONL 내보내기              [기존]

도구(D)
  ├── ML·애드온                     [기존 버튼 계열]
  └── …

도움말(H)
  └── 운영 유의사항 (doc/10 링크·내장)
```

## 3. 메인 셸 레이아웃 (러프 와이어)

```mermaid
flowchart TB
  subgraph MainShell [MainShell QMainWindow]
    MB[menu_bar_HTS]
    TB[toolbar_mini]
    subgraph center [central_QTabWidget]
      T1[tab_QuickTrading]
      T2[tab_Quote]
      T3[tab_Chart]
    end
    DS[status_bar_profile_ws_latency]
    BN[banner_live_or_paper]
  end
  MB --> TB
  TB --> BN
  BN --> center
  center --> DS
```

### 3.1 탭별 역할

| 탭 | 구성 요소 (러프) |
|----|------------------|
| **빠른 매매** | 기존 MVP 스택(자격·볼트·핑·잔고·주문·로그) 세로 스크롤 또는 그룹박스 동일 |
| **시세 요약** | 종목코드, [조회], 테이블: 현재가·대비·등락률·거래량 (API 응답 필드 매핑) |
| **차트** | 소스 배지 `Tier_C`, 기간·이동평균 토글, 캔들 시리즈 |

```mermaid
flowchart LR
  subgraph tabQuote [시세_요약]
    symQ[symbol_lineedit]
    btnQ[refresh_button]
    tblQ[quote_table]
    badgeQ[badge_Tier_A_REST]
  end
  symQ --> btnQ --> tblQ
  btnQ --> badgeQ
```

```mermaid
flowchart LR
  subgraph tabChart [차트_OHLC_TierC]
    badgeC[badge_Tier_C]
    comboI[interval_stub]
    chartW[Candlestick_series]
  end
  badgeC --> comboI --> chartW
```

## 4. API 한계 안내 카드 (UX 원칙)

- WebSocket 미연결 시: 호가·틱 타임라인은 **“실시간 미연결(REST 폴링/지연 가능)”** 카드 표시.
- Tier_C 차트: **“참고용·KIS 호가와 불일치 가능”** 문구 고정.
- TR·필드 변경: [03-kis-integration.md](03-kis-integration.md) 기준 **개발자 포털 우선** 안내.

## 5. 설정 키 네임스페이스 초안 (`gui_settings.json` schema≥3)

공통 규칙: 키는 `snake_case`, 프로필 무관 항목은 접두사 없음.

| 키 | 타입 | 의미 |
|----|------|------|
| `schema` | int | ≥3 일 때 HTS 확장 필드 활성 |
| `startup_profile_kind` | str | `paper` / `live` |
| `hts_use_tabbed_shell` | bool | `true` 면 MainShell+탭 (기본 권장) |
| `hts_chart_show_ma` | bool | Tier_C 차트 MA 표시 |
| `hts_chart_ma_period` | int | MA 기간 기본값 |
| `hts_ws_enabled_env` | bool | `AST_KIS_WS=1` 과 조합 시 Tier_B 시도 (실험) |
| `hts_quote_auto_refresh_sec` | int | 0 이면 자동 갱신 안 함 |
| `account_cano` / `account_acnt_prdt_cd` | str | 기존 |

> **UI**: “HTS 환경…” 다이얼로그에서 위 항목 편집(1차는 체크박스·스핀박스 중심).

## 6. GUI 패널 ↔ pytest 매핑 (추적)

| 패널·위젯 | 회귀 테스트 모듈 | 비고 |
|-----------|-----------------|------|
| Quick `btn_ping`, `btn_bal`, `btn_buy/sell`, 자격 필드 전부 | `tests/gui/test_paper_gui_respx.py`, `tests/gui/test_gui_expanded.py` | `MainWindow.*` 속성 별칭 유지 |
| 설정 `SettingsDialog` | `tests/gui/test_settings_dialog_qt.py` | |
| 시세 `btn_quote_refresh`(추가 시) | 신규 respx 라우트 | |
| 차트 패널 | `local_full_gui` 또는 스킵(선택) | QtCharts 헤비 |

자세한 케이스는 [06-testing-strategy.md](06-testing-strategy.md)에 Phase 완료 시 한 줄 추가.

## 7. 구현 단계와 본 저장소 상태

| Phase | 상태 |
|-------|------|
| P1 MainShell·탭·Quick 이관 | 코드 반영 (`MainShell` + `TradingQuickPanel` + `MainWindow` 별칭) |
| P2 TR 레지스트리 | `kis_core/domestic/tr_registry.py` |
| P3~P5 시세·차트·주문 고도화 UI | 시세 패널+API 스텁, Tier_C 차트, 주문 패널 placeholder |
| P6 WS 선택 | 스텁 + 상태 배지 + env 플래그 |

## 8. 런타임·테스트 환경 변수

| 변수 | 의미 |
|------|------|
| `AST_GUI_TABBED` | 프로세스에 `0` 설정 시 설정의 탭형 셸 옵션과 무관하게 **단일 Quick 패널**(회귀·헤드리스 안정성). 테스트에서 기본 사용. |
| `AST_GUI_ALLOW_QCHARTS` | `1/true/on` 일 때만 `ChartPanel` 에서 PySide QtCharts 로드 시도 (오프스크린 GPU 이슈 완화). 미설정 시 ASCII 스파크라인 우선. |
| `AST_KIS_WS` | Tier_B 브리지 활성 플래그 후보 (`kis_core.ws_optional`). |

---

**변경 이력**

- 초안 작성: HTS 확장 계획 승인에 따름.

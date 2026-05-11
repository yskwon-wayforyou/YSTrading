# 사이클 II — 기획 산출: 상품성 개선 (기획 Agent)

> **역할**: [agent-prompts/agent-hts-planning-system-ko.md](agent-prompts/agent-hts-planning-system-ko.md) 가정 하에 본 스프린트 범위·수용 기준을 고정한다.  
> **상위 IA**: [25-shinhan-ref-hts-ia-requirements-ko.md](25-shinhan-ref-hts-ia-requirements-ko.md) (v1 유지, 본 문서가 **확장 백로그**)

## 1. Executive summary

사용자가 HTS에 기대하는 **조회 → 분석 → 주문** 흐름을 끊지 않도록, **문서화된 Tier 한계** 안에서 UI·데이터 연동을 보강한다.  
이번 사이클에서는 **REST(Tier_A)** 중심으로 상품성을 올리고, **WebSocket·외부 뉴스 API** 는 UI 자리·링크만 확정한다.

## 2. 목표 (이번 사이클)

| ID | 목표 |
|----|------|
| G1 | **현황(SCR-HOME)**: 마지막 통합잔고 응답을 **표·KPI 요약**으로 시각화(데이터 없을 때 Empty State). |
| G2 | **시세(SCR-QUOTE)**: 종목 입력 **정규화(숫자 6자리)** , 핵심 필드 **상단 고정 표시**, **주문 티켓 반영** 액션. |
| G3 | **차트(SCR-CHART)**: Tier_C `seed_closes` 기준 **가짜 시간봉(일/주/월/분) 집계 UI** + **초봉은 비활성·Tier_B 안내**. |
| G4 | **매매(SCR-ORDER)**: **예상 주문금액(수량×가격)** 표시, **원화 금액 → 수량 채우기(지정가 기준)** 보조 입력. |
| G5 | **뉴스·공시(SCR-MKTINFO)**: API 없이 **DART 등 외부 링크**(코드 기반) + 면책 문구. |
| G6 | **거래·손익(SCR-HISTORY)**: KIS 체결 TR 연동 전 **감사 이벤트 스토어 기반 활동 블래터**(필터: 주문·잔고·시세). |

## 3. MoSCoW (스코프 고정)

| 항목 | 우선순위 | 비고 |
|------|----------|------|
| 잔고 파싱·현황 테이블 | Must | 스키마 변동 시 [balance_summary](packages/gui_desktop/balance_summary.py)만 수정 |
| 시세→주문 동기화 | Must | 실시간 호가 아님(배지 유지) |
| 금액→수량 보조 | Must | 0 나누기·음수 방지 |
| 차트 봉 선택 UI | Must | 데이터는 시뮬레이션 명시 |
| 공시 외부 링크 | Should | 브라우저 기본 앱 |
| 활동 블래터 | Should | SQLite EventStore 읽기 전용 |

## 4. 화면별 수용 기준 (AC)

### SCR-HOME

- **AC-HOME-01**: 통합잔고 조회 **성공 직후** 현황 탭에 보유 목록이 갱신된다(또는 `output1` 없으면 “보유 0건” 안내).  
- **AC-HOME-02**: REST 실패 시 표는 유지·오류는 기존 메시지 박스 정책 유지.

### SCR-QUOTE

- **AC-QUOTE-01**: `005930`, `5930` 입력 시 동일하게 `005930` 으로 조회 시도.  
- **AC-QUOTE-02**: 시세 조회 성공 시 **현재가·전일대비**류 필드가 표 상단에 노출(필드명은 API 응답 키 기준).  
- **AC-QUOTE-03**: 「주문에 반영」 클릭 시 매매 탭의 종목·가격 필드가 갱신된다.

### SCR-CHART

- **AC-CHART-01**: 봉 단위 콤보 변경 시 차트(또는 스파크라인)가 재계산된다.  
- **AC-CHART-02**: 초봉 항목은 비활성 또는 선택 시 Tier_B 안내.

### SCR-ORDER

- **AC-ORDER-01**: 수량·가격 변경 시 **예상 금액** 라벨이 갱신된다.  
- **AC-ORDER-02**: 원화 입력 후 「수량 채우기」 시 `floor(원화/지정가)` 가 수량에 반영된다.

### SCR-MKTINFO / SCR-HISTORY

- **AC-INFO-01**: 종목코드가 있으면 DART 검색 URL을 열 수 있다.  
- **AC-HIST-01**: 최근 이벤트가 표에 표시되고 새로고침으로 갱신된다.

## 5. 가정·제외

- **종목명 검색 TR** 은 이번 사이클 **제외**(포털 TR 확정 시 사이클 III).  
- **미체결·예수금 단독 TR** 은 기존 응답 내 필드가 있으면 KPI에 반영, 없으면 “—”.

## 6. 추적

| 요구 ID | 구현 앵커 | 디자인 | 테스트 |
|---------|-----------|--------|--------|
| G1–G6 | 패키지 `gui_desktop/*` | [29](29-design-cycle2-product-improvement-ko.md) | [30](30-test-cycle2-plan-report-ko.md) |

*버전*: 2.0 · 사이클 II 기획 확정본

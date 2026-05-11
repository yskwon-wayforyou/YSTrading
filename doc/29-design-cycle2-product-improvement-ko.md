# 사이클 II — 디자인 산출: 상품성 개선 (디자인 Agent)

> **근거 기획**: [28-plan-cycle2-product-improvement-ko.md](28-plan-cycle2-product-improvement-ko.md)  
> **토큰 상위**: [26-ui-visual-spec-modern-fintech-ko.md](26-ui-visual-spec-modern-fintech-ko.md) — 본 문서는 **컴포넌트·레이아웃 델타**만 정의한다.

## 1. SCR-HOME · TPL-Dashboard 보강

- **구역 A (고정 높이 ~72px)**: 3열 `QHBoxLayout` — `예수금/가용`, `총평가`, `추정손익(가능 시)` 각각 `QLabel` 카드형(배경 `surface-elev`, 패딩 `space.md`). 값 없으면 `—`.  
- **구역 B**: `QTableWidget` — 컬럼: `종목코드 | 종목명 | 보유수량 | 평균매입 | 현재가 | 평가금액`(API 키 매핑 실패 시 원문 키·값 fallback). 행 높이 28px.  
- **구역 C**: 기존 「잔고 조회 실행」 Primary 버튼 유지.

**Empty state**: 표 0행일 때 표 하단에 secondary 색 한 줄: “통합잔고 조회를 실행하면 여기에 반영됩니다.”

## 2. SCR-QUOTE

- 검색 행: `QLineEdit` + Primary `시세 조회` + Secondary `주문에 반영`.  
- **핵심 시세 카드**(표 위): 두 열 그리드로 `현재가 | 전일대비 | 등락률 | 거래량`(응답에 없으면 숨김).  
- 상세 표: 나머지 키·값(최대 40행 유지).

## 3. SCR-CHART

- 툴바: `QComboBox` 라벨 “봉(시연)” — 항목: `일`, `주`, `월`, `분(시뮬)`, `초(Tier_B 필요)` — 마지막은 `setEnabled(False)` + `setToolTip`.  
- 보조 `QLabel`: “Tier_C 데모 데이터 — 실시간과 무관” 항시 표시.

## 4. SCR-ORDER (매매·주문 탭 내 티켓 구역)

- 주문 행 아래 **한 줄 요약**: `예상 주문금액: ₩{천단위}` — `QLabel` `objectName: orderNotionalHint`.  
- 서브 행: `목표금액(원)` `QLineEdit` + Secondary `금액→수량 채우기`.  
- 검증: 가격≤0 또는 금액 파싱 실패 시 `QMessageBox.warning` — 디자인상 붉은 배너는 사용하지 않고 기존 대화상자 유지.

## 5. SCR-MKTINFO

- 본문: 면책 문구 + **외부 링크 행**: `금융감독원 전자공시(DART)` `QPushButton` 또는 `QLabel` rich text `<a href=...>`.

## 6. SCR-HISTORY

- 상단 `QComboBox`: 필터 `전체 | 매매·주문 | 시세·잔고`.  
- 본문 `QTableWidget`: `시각 | 프로필 | 종류 | 요약` (매매 탭 로그 테이블과 동일 패밀리).

## 7. 접근성

- 금액·수량은 **키보드 Tab** 순서: 종목 → 수량 → 가격 → 금액보조 → 매수 → 매도.  
- 링크/버튼에 **포커스 링**(QSS `:focus` 는 전역 테두리 활용).

*버전*: 2.0

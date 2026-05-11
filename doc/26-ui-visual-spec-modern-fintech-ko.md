# UI 시각 스펙 · 모던 피처테크 (PySide6 / QSS)

> **근거 에이전트**: [agent-prompts/agent-ui-design-system-ko.md](agent-prompts/agent-ui-design-system-ko.md) · IA: [25-shinhan-ref-hts-ia-requirements-ko.md](25-shinhan-ref-hts-ia-requirements-ko.md)

## 디자인 원칙

1. **밀도**: 한 화면에 핵심 KPI 7±2 규칙 준수, 보조 정보는 접기.  
2. **신뢰**: 모의는 **블루** 톤, 실전은 **앰버/레드 포그라운드** 경고색(토큰).  
3. **계층**: 카드 헤더 32px 고정 높이, 본문 8px 바닥 패딩.  
4. **피드백**: 비동기 작업은 상태바에 **스피너 문자열**(텍스트)로 충분.  
5. **일관된 숫자**: 주가·금액은 **천단위 콤마**, 손실은 레드 클래스.

## 디자인 토큰

| Token | 값 | 비고 |
|-------|-----|------|
| `color.surface` | `#161a22` | 다크 카드 바탕 |
| `color.surface-elev` | `#1e2430` | 상단 헤더·탭 활성 |
| `color.border-subtle` | `#2f3644` | 구분선 |
| `color.text.primary` | `#ebeff5` | 본문 |
| `color.text.secondary` | `#9aa4b8` | 보조 |
| `color.accent` | `#2563eb` | 포커스·링크 느낌(BT 레퍼런스 피하게: 너무 채도 높게 쓰지 말 것) |
| `color.up` | `#34d399` | 상승(라이트: `#049c6b`) |
| `color.down` | `#f87171` | 하락 |
| `space.xs/sm/md/lg` | `4/8/12/16 px` | 4의 배수 |
| `radius.card` | `6px` | 카드 라운드 |
| `font.ui` | `13px`(기본) | 표는 `12–13px` |

## 레이아웃 템플릿

### TPL-Dashboard (`SCR-HOME`)

```
┌─ 상단: 모드 배너 ─────────────────────────────────┐
├ KPI Row (4 카드 고정 높이) ─────────────────────────┤
├ 테이블: 잔고 (스크롤) ───────────────────────────────┤
└ 하단 고정 높이: 미체결/알림 (옵션) ──────────────────┘
```

열 비율(잔고): `종목코드 .12 | 이름 .26 | 평단 .13 | 현재가 .13 | 평평균금액 .16 | 평평금액 .2`

### TPL-ChartOrder

- 왼쪽 60%: 차트 + 툴바(시간봉).  
- 오른쪽 40%: 주문 티켓(고정 최소 너비 360px).

### TPL-Blotter

- 상단 필터 바(날짜·매도/매수).  
- 본문 split: 주문 vs 체결 vs 손익 요약.

## 컴포넌트 가이드

| 컴포넌트 | 규칙 |
|----------|------|
| `OrderTicket` | Primary 버튼은 단일, Secondary는 취소 |
| `DataTable` | 헤더 배경 `surface-elev`, 행 높이 28px |
| `SearchField` | Clear 버튼·엔터 핫키 |
| `EmptyState` | 아이콘 대신 짧은 문구 + CTA |

## QSS 적용

앱 부트스트랩에서 `packages/gui_desktop/hts_styles.py` 의 `apply_app_style()` 호출.  
전역 Selection: `background: color.accent @ 30% opacity` 수준.

## 접근성

- Tab 순서: 배너 → KPI → 테이블 → 주요 버튼.  
- 색만으로 상승/하락 구분하지 말고 **부호(+/-)** 유지.

## Do / Don’t

- **Do**: 실전/모의 전환은 **항상 시각적 구분**.  
- **Don’t**: 웹 뱅킹과 혼동되는 **초록/빨강만**으로 구분.

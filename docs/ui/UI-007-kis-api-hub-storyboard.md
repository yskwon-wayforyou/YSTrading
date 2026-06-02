# UI-007 — KIS OpenAPI 기능 허브 (아이콘·내비·콘티)

| TraceID | UI-007 |
|---------|--------|

## 목적

- KIS OpenAPI **전체 API(334+)** 를 한 화면에서 탐색한다.
- **구현됨 / 허브·스텁 / 카탈로그만** 상태를 아이콘·색으로 구분한다.
- 사용자는 **더블클릭**으로 연결된 HTS 탭으로 이동하거나 공식 샘플 문서를 연다.

## 정보 구조 (IA)

```mermaid
flowchart TB
  shell[MainShell 탭]
  hub[KIS 기능 탭]
  cat[상품군 필터 콤보]
  search[검색]
  table[API 테이블]
  shell --> hub
  hub --> cat
  hub --> search
  hub --> table
  table -->|구현됨| tabs[현황 / 종목 / 주문 / 주문조회]
  table -->|미구현| doc[공식 GitHub 샘플]
```

## 화면 와이어 (텍스트 콘티)

```
┌─────────────────────────────────────────────────────────────┐
│ [아이콘] KIS 기능 — OpenAPI 전체 목록                        │
├─────────────────────────────────────────────────────────────┤
│ 상품군 [전체 ▼]   검색 [___________]   [OPS-006 문서]        │
├──────┬──────────┬─────────────┬──────────┬────┬───────────┤
│ 상태 │ 상품군   │ API ID      │ 앱 화면  │ M  │ Path      │
├──────┼──────────┼─────────────┼──────────┼────┼───────────┤
│ ●구현│ domestic │ inquire_…   │ 현황·잔고│ GET│ /uapi/…   │
│ ○카탈│ overseas │ …           │ KIS 허브 │ —  │ —         │
└──────┴──────────┴─────────────┴──────────┴────┴───────────┘
│ 표시 N건 · 구현됨 X건 · 전체 334건                            │
└─────────────────────────────────────────────────────────────┘
```

## 아이콘·색 (Qt 표준)

| 상태 | 표시 | 의미 | 더블클릭 동작 |
|------|------|------|----------------|
| 구현됨 | 녹색 텍스트 | REST wrapper + 화면 연동 | 해당 탭으로 포커스 |
| 허브·스텁 | 기본 | 메뉴·화면 예정 매핑 | 안내 + GitHub 링크 |
| 카탈로그만 | 기본 | 문서·목록만 | 안내 + GitHub 링크 |

추가 아이콘(탭·메뉴) 권장:

- `현황`: SP_DriveHDIcon 또는 커스텀 잔고 아이콘
- `종목 조회`: SP_FileDialogDetailedView
- `매매·주문`: SP_ArrowForward
- `KIS 기능`: SP_ComputerIcon

## 화면 ↔ API 매핑 (구현 완료)

| 탭 | API ID | 비고 |
|----|--------|------|
| 현황 | `inquire_balance` | 복수 계좌 순회 |
| 종목 조회 | `inquire_price` | 시세 패널 |
| 매매·주문 | `order_cash` | RiskGuard 경유 |
| 주문 조회 | `inquire_daily_ccld` | OrderExtrasPanel |
| (자동) | `auth_token` | 연결 확인 |

## 관련 산출물

- 카탈로그 정본: [OPS-006-kis-openapi-catalog.md](../operations/OPS-006-kis-openapi-catalog.md)
- 생성 JSON: `resources/kis_openapi_catalog.json`
- 코드: `packages/gui_desktop/kis_api_hub_panel.py`

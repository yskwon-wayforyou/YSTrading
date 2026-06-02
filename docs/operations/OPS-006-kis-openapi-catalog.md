---
title: OPS-006 KIS OpenAPI 카탈로그 (완성본)
trace_id: OPS-006
status: active
---

## 요약

- **총 API 수(공식 샘플 `examples_llm` 기준)**: 334
- **앱 REST 구현 완료**: 5 (토큰·잔고·현재가·현금주문·당일체결)
- **재생성**: `python3 scripts/generate_kis_openapi_catalog.py`
- **머신 readable JSON**: `resources/kis_openapi_catalog.json`

## 카테고리별 전체 목록

- [auth (2)](./kis-catalog/auth.md)
- [domestic_stock (156)](./kis-catalog/domestic_stock.md)
- [domestic_bond (18)](./kis-catalog/domestic_bond.md)
- [domestic_futureoption (43)](./kis-catalog/domestic_futureoption.md)
- [overseas_stock (50)](./kis-catalog/overseas_stock.md)
- [overseas_futureoption (35)](./kis-catalog/overseas_futureoption.md)
- [elw (24)](./kis-catalog/elw.md)
- [etfetn (6)](./kis-catalog/etfetn.md)

## 앱 화면 ↔ API 매핑

| 화면(탭/메뉴) | 연결 API (구현됨) |
|---------------|-------------------|
| 현황 · 잔고 | `inquire_balance` |
| 종목 조회 | `inquire_price` |
| 매매·주문 | `order_cash` |
| 주문 조회 | `inquire_daily_ccld` |
| KIS 기능 허브 | 전체 카탈로그 탐색 + 미구현 API 스텁·문서 링크 |
| 증권사 연결 확인 | `auth_token` |

UI 콘티: [UI-007-kis-api-hub-storyboard.md](../ui/UI-007-kis-api-hub-storyboard.md)

## 계좌 식별 (KIS REST 아님)

- `packages/kis_core/domestic/accounts.py` — secrets/gui_settings 기반 계좌 목록
- `packages/gui_desktop/account_selector.py` — 콤보박스 UX

## 확장 절차

1. `tr_registry.py`에 path·TR_ID 등록
2. `kis_core/domestic/*.py` wrapper
3. `kis_api_hub_panel` 또는 해당 기능 탭 연동
4. respx 단위 테스트 + GUI/시나리오

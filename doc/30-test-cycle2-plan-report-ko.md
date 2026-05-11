# 사이클 II — 테스트 계획·실행 리포트 (테스트 Agent)

> **근거**: [28-plan-cycle2-product-improvement-ko.md](28-plan-cycle2-product-improvement-ko.md) · [29-design-cycle2-product-improvement-ko.md](29-design-cycle2-product-improvement-ko.md)  
> **에이전트 프롬프트**: [agent-prompts/agent-test-qa-system-ko.md](agent-prompts/agent-test-qa-system-ko.md)

## 1. 신규·갱신 테스트 케이스 (Given / When / Then)

| TC ID | 범위 | Given | When | Then |
|-------|------|-------|------|------|
| TC-C2-U-01 | 단위 | 샘플 잔고 JSON (`output1` 1건) | `summarize_balance_for_ui` 호출 | holdings 1건·KPI dict 비어있지 않음 |
| TC-C2-U-02 | 단위 | `"5930"`, `"005930"` | `normalize_domestic_symbol` | `"005930"` |
| TC-C2-GUI-01 | GUI | tabbed `MainWindow`, noop 메시지 | 대시보드 잔고 버튼으로 `on_balance` 모의 | 스냅샷 반영 또는 empty 안내(크래시 없음) |
| TC-C2-GUI-02 | GUI | 시세 탭, respx mock | 「주문에 반영」 | `quick.sym`·`quick.px` 갱신 |
| TC-C2-GUI-03 | GUI | 매매 탭 | 금액 입력 후 수량 채우기 | `qty`가 `floor(금액/가격)` |
| TC-C2-GUI-04 | GUI | 기존 회귀 | pytest 전체 | P0 시나리오 유지 |

## 2. 자동화 매핑

| TC ID | 파일·노드 |
|-------|-----------|
| TC-C2-U-01~02 | `tests/unit/test_balance_summary.py` |
| TC-C2-GUI-01 | `tests/gui/test_dashboard_balance_snapshot.py` |
| TC-C2-GUI-02 | `tests/gui/test_quote_apply_to_order.py` |
| TC-C2-GUI-03 | `tests/gui/test_order_notional_and_fill_qty.py` |
| TC-C2-GUI-04 | `pytest` 전체 |

## 3. 테스트 실행 리포트 — 1차 실행

| 일시 | 명령 | 결과 | 비고 |
|------|------|------|------|
| 2026-05-10 | `python -m pytest -q` | **70 passed**, 2 skipped | 신규 TC-C2-* 포함, 전체 회귀 통과 |

## 4. 실패 내역·조치 (코딩 Agent)

| TC ID | 실패 원인 | 조치 | 상태 |
|-------|-----------|------|------|
| — | 1차 실행에서 실패 없음 | — | — |

## 5. 재테스트 리포트

| 일시 | 명령 | 결과 | 비고 |
|------|------|------|------|
| 2026-05-10 | 동일 (`python -m pytest -q`) | **70 passed**, 2 skipped | §4 수정 사항 없음 — 재실행 결과 동일 확인 |

---

*작성 규칙*: 1차 실행 후 §3을 채우고, 실패 시 §4·§5를 갱신한다.

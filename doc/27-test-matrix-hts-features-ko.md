# HTS 기능 ↔ 테스트 매트릭스

> **근거**: [agent-prompts/agent-test-qa-system-ko.md](agent-prompts/agent-test-qa-system-ko.md) · IA: [25-shinhan-ref-hts-ia-requirements-ko.md](25-shinhan-ref-hts-ia-requirements-ko.md)

## 범례

| 상태 | 의미 |
|------|------|
| A | Automated (pytest) |
| M | Manual / UAT |
| B | Blocked (계정·라이선스) |

## 매트릭스

| 기능 ID | 설명 | 화면 | 테스트 ID | 유형 | 상태 |
|---------|------|------|-----------|------|------|
| F-HOME-01 | 현황 탭 표시 | SCR-HOME | TC-GUI-HTS-001 | A | Automated |
| F-HOME-02 | 잔고 조회 버튼 → 기존 핸들러 연결 | SCR-HOME | TC-GUI-HTS-002 | A | Automated |
| F-QUOTE-01 | 시세 탭 로드 | SCR-QUOTE | TC-GUI-HTS-003 | A | Automated |
| F-CHART-01 | 차트 탭 로드 | SCR-CHART | TC-GUI-HTS-004 | A | Automated |
| F-ORDER-01 | 매매 탭 | SCR-ORDER | TC-GUI-HTS-005 | A | Automated |
| F-INFO-01 | 뉴스·공시 플레이스홀더 | SCR-MKTINFO | TC-GUI-HTS-006 | A | Automated |
| F-HIST-01 | 거래·손익 플레이스홀더 | SCR-HISTORY | TC-GUI-HTS-007 | A | Automated |
| F-ADV-01 | 매매 고도화 탭 | SCR-ADV | TC-GUI-HTS-008 | A | Automated |
| F-MENU-01 | 메뉴 액션으로 탭 전환 | 전역 | TC-GUI-HTS-009 | A | Automated |
| F-LIVE-01 | 실전 주문 이중 확인 | SCR-ORDER | TC-UAT-LIVE-01 | M | Manual |
| F-WS-01 | WS 미설정 시 초봉 비활성 | SCR-CHART | TC-MAN-WS-01 | M | Manual |
| F-C2-HOME-02 | 잔고 응답 → 현황 표 갱신 | SCR-HOME | TC-C2-GUI-01 | A | Automated |
| F-C2-QUOTE-02 | 시세 → 주문 필드 반영 | SCR-QUOTE | TC-C2-GUI-02 | A | Automated |
| F-C2-ORDER-02 | 예상금액·금액→수량 | SCR-ORDER | TC-C2-GUI-03 | A | Automated |
| F-C2-U-01 | 잔고 파싱·종목코드 정규화 단위 | 단위 | TC-C2-U-01, TC-C2-U-02 | A | Automated |

## 자동화 파일

- `tests/gui/test_hts_navigation_smoke.py` — TC-GUI-HTS-001~009 (탭 수·위젯 존재·메뉴 트리거).
- 사이클 II: `tests/unit/test_balance_summary.py`, `tests/gui/test_dashboard_balance_snapshot.py`, `tests/gui/test_quote_apply_to_order.py`, `tests/gui/test_order_notional_and_fill_qty.py` — [30](30-test-cycle2-plan-report-ko.md).

## 갱신 규칙

기능 추가 시 **행 추가 + 구현 PR에 테스트 동반**이 원칙이다.

# 06 — 테스트 전략·케이스 카탈로그

## 1. 피라미드

| 층 | 범위 | 도구 |
|----|------|------|
| Unit | DTO, RiskGuard, 토큰 캐시 | pytest |
| Contract | 고정 JSON 픽스처 vs 파서 | pytest |
| Integration | httpx MockTransport / respx | pytest |
| E2E 실계좌 | **사용자 수동 UAT** | CI 제외 ([07](07-security-and-uat.md)) |

## 2. P0 케이스 (Given-When-Then)

### TC-P0-01 프로필·URL 혼선

- **Given** `KisProfile(kind=paper)` 이고 `base_url` 이 실전 호스트 목록에 매칭됨  
- **When** 클라이언트 생성 또는 첫 요청 전 검증  
- **Then** `ProfileMismatchError` 발생·기동 실패

### TC-P0-02 토큰 만료

- **Given** 캐시된 토큰이 만료됨  
- **When** API 호출 401 응답  
- **Then** 토큰 1회 재발급 후 동일 요청 재시도, 재실패 시 사용자 알림용 예외

### TC-P0-03 주문 입력 검증

- **Given** 수량 0 또는 음수 또는 가격 미충족  
- **When** `OrderService.place_order`  
- **Then** KIS 호출 없이 검증 예외

### TC-P0-04 네트워크·5xx

- **Given** 타임아웃 또는 500  
- **When** 조회 요청  
- **Then** 재시도 정책 또는 단일 실패로 매핑된 에러 타입

### TC-P0-05 멱등성 (정책)

- **Given** 동일 `client_order_id` 로 재전송  
- **When** 사용자가 재시도 클릭  
- **Then** 서버 중복 가능성 안내 또는 클라이드 수준 차단 정책 문서화 (구현 단계에서 선택)

### TC-P0-06 실계좌 가드

- **Given** `kind=live`  
- **When** 주문 버튼 클릭  
- **Then** 확인 대화상자 1회 이상·로그 기록

## 3. 모의투자 패리티 체크리스트 (수동/UAT 참고)

- 모의에서 수행한 시나리오(조회→주문→확정)를 실계좌 UAT 에서 동일 순서로 반복한다.

## 4. GUI 회귀 보조 (헤드리스·respx)

- `tests/gui/conftest.py`: `run_blocking` 호출을 **스레드에서 `asyncio.run`** 하도록 바꿔, **PySide6 메인 스레드 + respx** 조합에서 간헐 교착을 피한다.
- **`AST_GUI_TABBED=0`** (테스트 autouse): 기본 회귀는 **탭 없이 Quick 패널만** 띄워 `qtbot.mouseClick` 신뢰도를 유지한다. 시세 탭 시나리오는 `main_window_tabs` 픽스처로 **탭형**을 켠다.
- **전체 HTS UI·메뉴·Tier 매핑**: [11-hts-ui-and-features-ko.md](11-hts-ui-and-features-ko.md).
- **기능 ↔ 테스트 ID 매트릭스**: [27-test-matrix-hts-features-ko.md](27-test-matrix-hts-features-ko.md) · 탭·메뉴 스모크는 `tests/gui/test_hts_navigation_smoke.py`.

## 5. 데스크톱 프리즈(PyInstaller) 회귀

- **목적**: 패키징 누락 모듈으로 인한 즉시 종료 방지.
- **범위**: CI `desktop-artifacts` 잡 또는 릴리스 직전 로컬에서 `python scripts/build_desktop_bundle.py` 성공 여부.
- **스모크**: 산출 실행 파일/앱을 **헤드리스에서는 생략**하고, 사람이 창 표시까지 확인할 수 있는지 UAT에 한 줄 포함 ([09-distribution-deliverables.md](09-distribution-deliverables.md)).

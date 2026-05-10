# 03 — 한국투자증권 Open API 연동

> **문서 기준일**: 구현 시점 기준. 공식 개발자 포털의 최신 URL·TR ID·필드명을 우선한다.

## 1. 환경 URL (참고)

| 구분 | 용도 | 비고 |
|------|------|------|
| 모의투자 | 샌드박스 REST | 개발자 포털에 안내된 **모의투자** 베이스 URL 사용 |
| 실전투자 | 운영 REST | **실전투자** 베이스 URL 사용 |

앱에서는 `KisProfile.base_url` 으로만 구분하고, 하드코딩 대신 **설정 파일·환경 변수**에서 주입한다.

## 2. OAuth2 액세스 토큰

- 일반적인 흐름: `POST` 로 `appkey`/`appsecret`/`grant_type=client_credentials` 전달 → `access_token`·`expires_in` 수신.
- 토큰은 메모리 캐시 + 만료 전 갱신. 401 시 1회 재발급 후 재시도 정책 ([06](06-testing-strategy.md)).

## 3. 공통 헤더 (REST)

요청별로 공식 문서에 정의된 헤더를 설정한다 (예시 개념):

- `authorization`: `Bearer {access_token}`
- `appkey`, `appsecret`
- `tr_id`: 거래별 TR 코드 (모의/실전 TR 코드가 **다를 수 있음**)
- `custtype`: 개인(P) 등

## 4. 구현 매핑 (`kis_core`)

| 모듈 | 역할 |
|------|------|
| `config.KisProfile` | paper/live + base_url + 자격증명 |
| `auth.AccessTokenManager` | 토큰 발급·캐시 |
| `client.KisHttpClient` | 공통 헤더·에러 파싱·타임아웃 |
| `domestic.*` | 국내주식 조회/주문 (확장) |

## 5. 프로필 혼선 방지 체크리스트

- [ ] `paper` 프로필 JSON에 실전 `base_url` 이 없는가?
- [ ] `live` 주문 화면에 **시각적 경고**(배너 색상/문구)가 있는가?
- [ ] TR ID 가 모의용/실전용으로 바뀌는 엔드포인트는 **프로필별 매핑 테이블**로 관리하는가?
- [ ] 로그에 앱키·시크릿·토큰 전량이 노출되지 않는가? ([07](07-security-and-uat.md))

## 6. 에러 처리

- HTTP 상태 + 응답 JSON `rt_cd`, `msg1` 등 공식 필드를 사용자 메시지로 매핑.
- 네트워크 타임아웃: 재시도 정책은 **조회와 주문을 구분** (주문은 멱등 키 정책과 함께).

## 7. 버전 관리

- 저장소에는 **실제 호스트 URL 문자열 예시**를 최소화하고, `doc/` 또는 `.env.example` 에 플레이스홀더만 둔다.

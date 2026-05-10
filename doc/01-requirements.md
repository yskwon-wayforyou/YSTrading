# 01 — 요구사항

## 1. 목표

- 한국투자증권(KIS) Open API를 이용한 **수동 주식 거래 데스크톱 GUI**를 제공한다.
- 동일 코드 경로로 **모의투자(paper)** 와 **실계좌(live)** 를 지원하며, **실계좌는 제품 스코프에서 필수**이다.
- 이후 **Addon** 형태로 자동매매·추론 모듈을 확장할 수 있는 **확장 경계**를 유지한다.
- 사용자 수동 거래 이벤트를 수집해 **학습 데이터(Tier3)** 로 활용할 수 있게 한다.
- GitHub Actions 기반 **CI/CD** 및 실험·모델 산출물 관리 **MLOps** 훅을 둔다.

## 2. 용어

| 용어 | 설명 |
|------|------|
| `paper` | 모의투자 API 프로필 (베이스 URL·앱키·시크릿·계좌 묶음) |
| `live` | 실계좌 API 프로필 |
| RiskGuard | 실계좌 주문 전 검증·확인·한도 등 안전장치 레이어 |
| Tier1~3 | 학습 데이터 계층 ([04-data-and-ml.md](04-data-and-ml.md)) |

## 3. 기능 요구사항

### 3.1 MVP (필수)

- **프로필 선택**: `paper` / `live` 중 하나를 명시적으로 선택 후 연결.
- **인증**: 앱키·앱시크릿·(필요 시) 계좌번호 등 설정 저장(로컬 암호화 권장, [07](07-security-and-uat.md)).
- **OAuth2 액세스 토큰** 발급·만료 시 갱신.
- **조회**: 잔고/보유 종목 등 KIS REST 조회 최소 1종 이상.
- **수동 주문**: 종목·가격·수량 입력 후 매수/매도 주문 요청 (`live` 시 이중 확인).
- **감사 로그**: 주문 요청·응답 메타데이터를 구조화해 로컬에 기록 ([07](07-security-and-uat.md)).

### 3.2 확장 (설계 포함, 구현은 단계적)

- Addon Host: 추론/정책 모듈이 **제안 주문**만 할 수 있고, 실행은 RiskGuard·사용자 정책 통과 후.
- 이벤트 스토어 Tier3 연동 ([04](04-data-and-ml.md)).
- 오프라인 학습 파이프라인 ([04](04-data-and-ml.md), [08](08-opensource-and-data-sources.md)).
- **HTS급 수동 매매 UI**(탭·시세·차트·설정·TR 중앙 레지스트리) 설계·연동 경계: **[11-hts-ui-and-features-ko.md](11-hts-ui-and-features-ko.md)** · 테스트는 [06-testing-strategy.md](06-testing-strategy.md) §4.

## 4. 비기능 요구사항

| ID | 항목 | 기준 |
|----|------|------|
| NFR-01 | 프로필 혼선 방지 | `paper` 로드 시 실서버 URL·키와 결합 불가 — 기동 실패 또는 거부 |
| NFR-02 | 실계좌 안전 | 주문 전 확인 대화상자, 감사 로그, (선택) 일일 한도 |
| NFR-03 | 테스트 | 모의 API·mock 기반 자동화에 집중; 실계좌 자동 주문 CI 금지 ([06](06-testing-strategy.md)) |
| NFR-04 | 재현성 | ML·데이터는 lock/스냅샷 해시로 버전 고정 ([05](05-ops-cicd-mlops.md), [08](08-opensource-and-data-sources.md)) |

## 5. 범위 외 / 면책

- 본 저장소는 **교육·개인 개발 목적**의 참고 구현이다. 실제 투자 손실·API 약관 위반·세법·자본시장법 준수는 **전적으로 사용자 책임**이다.
- KIS·KRX·데이터 제공자 약관을 준수해야 한다 ([08](08-opensource-and-data-sources.md)).

## 6. 개발 단계 (로드맵)

단계 번호는 **우선 순위 근사**이며, 병행 가능한 항목은 같은 스프린트에 묶을 수 있다.

| 단계 | 범위 | 산출·문서 |
|------|------|-----------|
| **A** 핵심 기능 | `kis_core`(paper/live), 조회·수동 주문, RiskGuard 최소 | [03](03-kis-integration.md), 테스트 [06](06-testing-strategy.md) |
| **B** 데이터·관측 | 이벤트 스토어, 감사 로그 UI, 데이터 export | [04](04-data-and-ml.md) Tier3 |
| **C** ML 루프 | 학습 파이프라인·데모 추론 addon·아티팩트 | [04](04-data-and-ml.md), [05](05-ops-cicd-mlops.md) ML 잡 |
| **D** **배포 산출물** | PyInstaller 번들 **+** Win **설치 프로그램(Inno)** · macOS **.app/.zip·DMG** CI; 릴리스 자산 업로드 | **[09-distribution-deliverables.md](09-distribution-deliverables.md)** |
| **E** 운영 강화 | 코드 서명·공증(macOS)·Windows 스토어 외 채널은 선택 | [07](07-security-and-uat.md), [09](09-distribution-deliverables.md) §5–6 |

**단계 D**가 이전 로드맵에 명시되지 않았다면, **설계 고정 후** 레포 내 `workflow_dispatch`/태그 기반 빌드로 채워 넣는다.

## 7. 추적

- API 문서 버전·갱신일: [03-kis-integration.md](03-kis-integration.md).
- 운영·유의사항 요약: [10-operational-notes-ko.md](10-operational-notes-ko.md).

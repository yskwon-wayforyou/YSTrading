# 10 — 운영 유의사항·체크리스트 (통합 안내)

이 문서는 **개발·테스트·실거래 접근 전** 한 번 정독하기를 권한다. 세부 설계는 각 장 링크를 따른다.

---

## 1. 법적·투자 면책

- 본 저장소는 **교육·연구 목적 참고 구현**이다.
- 실제 거래 손실, 증권사 약관·API 규칙 위반, 세법·자본시장법 이슈는 **전적으로 사용자 책임**이다.
- 더 상세 표현은 [01-requirements.md §5](01-requirements.md) 를 따른다.

---

## 2. API 키·볼트 (절대 유출 금지)

- **평문** App Key / Secret 을 채팅·이슈·git 커밋에 넣지 않는다.
- 채팅 등에 노출된 키는 **즉시 증권사 포털에서 폐기·재발급** 할 것으로 가정한다.
- 저장 방식은 [07-security-and-uat.md](07-security-and-uat.md)·[credentials/README.md](../credentials/README.md) 를 따른다.
  - **`AST_KIS_VAULT_KEY`** 는 git·로그에 남기지 않는다.
  - 기본 볼트 경로: `~/.auto_stock_trading/kis_vault.enc` (설정 저장 시).
- **모의 투자 키**는 사용할 준비가 된 뒤 [앱 → 설정…] 과 CLI `kis-vault encrypt` 로 추가하면 된다(미리 채워 둘 필요 없음).

---

## 3. 모의투자(paper) vs 실전(live)

- UI·볼트·내부 JSON 모두 **`paper` / `live`** 로 명시적으로 구분한다.
- 호스트 검증으로 **모의 계정에 실서버 URL** 이 붙는 실수 방지 등은 패키지 `kis_core`(프로젝트 소스)·[06-testing-strategy.md](06-testing-strategy.md) 참고.
- **시작 프로필**은 `gui_settings.json` 에 저장된다. 기본은 **모의(paper)**.
- 실계좌 주문 전 **확인 대화 상자·감사 로그**는 MVP 범위에 포함되어 있다([01](01-requirements.md)).

---

## 4. 앱 시작 시 환경

- 선택적으로 `.env` 를 읽어 **값이 비어 있는 환경 변수만** 채운다 ([env_bootstrap.py](../packages/gui_desktop/env_bootstrap.py)):
  - 탐색 순서: `./.env`, `~/.auto_stock_trading/.env`
  - **`AST_KIS_VAULT_KEY`** 등 여기 두면 편하지만 파일 권한·백업에 유의한다.
- `stock-gui` 실행 전 `pip install -e ".[gui]"`(ML·학습은 `.[gui,ml]`).

---

## 5. 학습 데이터· ML 데모

- 데모 모델은 **합성 시계열** 기반이며, **투자 조언 아님** ([04-data-and-ml.md](04-data-and-ml.md)).
- 패키지된 실행 파일에는 기본적으로 **sklearn 풀스택 번들이 아님** — 상세는 [09-distribution-deliverables.md](09-distribution-deliverables.md).

---

## 6. 테스트· CI

- PR/푸시 시: `ruff`, `pytest`, (후속 잡에서) ML 스모크 등 ([05-ops-cicd-mlops.md](05-ops-cicd-mlops.md)).
- **실계좌 자동 테스트는 금지** — 모의/mock 위주 ([06-testing-strategy.md](06-testing-strategy.md)).

---

## 7. 배포 빌드 (Windows/macOS/Android)

- 태그 `v*` 또는 수동 실행으로 바이너리 아티팩트가 생성된다 ([09](09-distribution-deliverables.md)): `desktop-artifacts.yml`(Win/Mac), **`android-apk.yml`(APK zip)**.
- **Android APK** 현재 버전은 **데스크톱 기능과 다른 Kotlin 셸**이므로 기능 동일 여부를 가정하지 않는다.
- **이메일로 APK 공유**: GitHub Actions **Artifacts**에서 `AutoStockTrader-android-debug-apk-zip` 를 내려받은 뒤 로컬에서 보낸다. `AST_SMTP_GMAIL` · `AST_SMTP_APP_PASSWORD`(또는 `.env.example` 의 대체 이름)가 있으면 `scripts/send_android_zip_email.sh` 로 SMTP 발송 가능. Himalaya 사용자는 `brew install himalaya` 후 `scripts/setup_himalaya_gmail.sh` 로 `~/.config/himalaya/config.toml` 생성(비밀번호는 헬퍼가 환경 변수에서 조회).
- 코드 서명·플레이 콘솔 업로드·윈/mac 서명 등 **상용 분배**는 별도([01 §7 로드맵 E](01-requirements.md)).

---

## 8. 증권사 API·외부 의존

- 엔드포인트·TR-ID 는 **문서 버전 변경**가 잦으므로 오류 발생 시 최신 매뉴얼 확인 ([03-kis-integration.md](03-kis-integration.md)).
- pykrx·오픈 데이터 출처 라이선스는 [08-opensource-and-data-sources.md](08-opensource-and-data-sources.md).

---

## 9. 체크리스트 (실전 접속 전 요약)

- [ ] 모의 계정으로 동일 플로(토큰·잔고·테스트 매수매도) 검증 완료
- [ ] `live` 전환 후에도 호스트가 실전 호스트임을 다시 확인
- [ ] 키·토큰이 로그 파일에 과다 기록되지 않았는지 [07 §2](07-security-and-uat.md) 검토
- [ ] 증권사 약관·일일 거래 한도·세금 개념 교차 확인(HTS 등)

---

## 10. 문서 목차 빠른 링크

| 주제 | 문서 |
|------|------|
| 요구·로드맵 | [01](01-requirements.md) |
| 아키텍처 | [02](02-architecture.md) |
| KIS 연동 | [03](03-kis-integration.md) |
| 데이터·ML | [04](04-data-and-ml.md) |
| CI/CD·릴리스 | [05](05-ops-cicd-mlops.md) |
| 테스트 전략 | [06](06-testing-strategy.md) |
| 보안·UAT | [07](07-security-and-uat.md) |
| 외부·OSS 출처 | [08](08-opensource-and-data-sources.md) |
| 데스크톱 배포물 | [09](09-distribution-deliverables.md) |
| **본 문서 — 운영 유의** | **10** |

---

*문서 수정 시 semver·changelog를 프로젝트 습관에 맞춰 갱신할 것.*

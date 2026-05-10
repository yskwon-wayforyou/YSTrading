# 07 — 보안·실계좌 UAT

## 1. 자격증명 저장

- 권장: OS 키체인 또는 암호화된 로컬 설정 파일(키 유도는 사용자 비밀번호 또는 OS 백엔드).
- **Fernet 볼트 (구현됨)**:
  - `credentials/kis_vault.enc`(또는 `AST_KIS_VAULT_PATH`)에 **AES(Fernet)** 로 암호화된 JSON을 둔다.
  - **복호화 키**는 환경변수 **`AST_KIS_VAULT_KEY` 하나**로만 제공하며 — **커밋·채팅 공유 금지**. 키는 `kis-vault gen-key` 로 재발행 가능(재발행 시 보 볼 전체를 새 키로 다시 `encrypt`).
  - CLI: **`kis-vault`** (`encrypt`, `verify`, `merge-existing`). 운영 절차: [credentials/README.md](../credentials/README.md).
  - GUI 메인: **보안키 생성·PC 저장** 후 **자격증명 볼트 저장·반영** 으로 `kis_vault.enc` 를 만들거나 갱신한다. **앱 → 설정…** 에서도 동일하게 볼트에 쓸 수 있다. 기본 경로는 `~/.auto_stock_trading/kis_vault.enc` (레포 `credentials/` 보다 사용자 경로가 우선). 시작 프로필은 `gui_settings.json` 에만 저장(키·시크릿 아님).
  - **채팅·메일 등에 노출된 AppKey/AppSecret 은 즉시 증권사 포털에서 폐기·재발급**한다고 가정하고 회전한다.

- MVP 평문 로컬 JSON은 **git 제외** (`vault_plain*.json` 등 패턴 무시 유지).

## 2. 로그 마스킹

- 앱 시크릿·`access_token`·계좌번호 전체는 로그에 남기지 않는다.
- 앞 4자리만 표시하거나 `[REDACTED]` 처리.

## 3. 실계좌 UAT 체크리스트 (사용자 수동)

실행 전: 모의투자에서 동일 시나리오 완료.

- [ ] 앱 상단/설정에 **실전** 표시 확인
- [ ] 잔고 조회 정상
- [ ] **최소 금액** 으로 지정가 1건 → 체결/미체결 상태 표시 확인
- [ ] 잘못된 호가/수량 입력 시 **API 호출 전 차단** 확인
- [ ] 감사 로그에 이벤트 기록 확인 (민감정보 없음)
- [ ] 앱 종료 후 토큰·키가 평문으로 남지 않음

## 4. 사고 대응

- 이상 주문 의심 시: 앱 종료·한투 HTS/앱에서 주문 취소·앱키 재발급 검토.

## 5. 관련 문서

- 요구사항: [01-requirements.md](01-requirements.md)
- 테스트: [06-testing-strategy.md](06-testing-strategy.md)
- 운영 유의 통합본: [10-operational-notes-ko.md](10-operational-notes-ko.md)

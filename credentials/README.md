# KIS 자격증명 볼트 (암호화)

평문 키는 **절대 커밋하지 않는다**. 이 디렉터리에는 **암호화된** `kis_vault.enc` 만 두고, 복호화 키는 환경변수 `AST_KIS_VAULT_KEY` 로만 공급한다.

## 절차

1. Fernet 키 생성 (한 번 만들고 비밀번호 관리자 등에만 보관):

   ```bash
   kis-vault gen-key
   ```

2. 평문 초안 (`vault_plain.example.json` 을 복사해 실제 값 채움 — 파일명은 예: `vault_plain.local.json`):

   ```bash
   cp credentials/vault_plain.example.json vault_plain.local.json
   # 편집 후 커밋 금지 — .gitignore 로 막을 것
   ```

3. 암호화 (같은 터미널에서 `AST_KIS_VAULT_KEY` export):

   ```bash
   export AST_KIS_VAULT_KEY='<gen-key 출력>'
   kis-vault encrypt --input vault_plain.local.json --output credentials/kis_vault.enc
   ```

4. 검증:

   ```bash
   kis-vault verify
   ```

5. 평문 파일 삭제: `vault_plain.local.json`

## 키 순환(API 재발급 시)

- **실전만** 바꿀 경우: 새 평문 조각 예시 `{ "live": { "app_key": "...", "app_secret": "...", "base_url": "..." } }` 를 JSON으로 저장 후:

  ```bash
  kis-vault encrypt --merge-existing --input patch_live_only.json --output credentials/kis_vault.enc
  ```

- 모의·실전 전부 교체: 전체 JSON으로 `encrypt`(merge 없이) 재실행.

## GUI

- 메인 창 순서 권장: **「암호화 보안키 생성·PC에 저장」** → Fernet 키를 만들고 현재 세션 및 `~/.auto_stock_trading/.env` 의 `AST_KIS_VAULT_KEY` 에 기록합니다.
- 모의·실전 App Key / Secret 을 채운 뒤 **「입력한 자격증명을 암호화 볼트에 저장·반영」** 하면 `~/.auto_stock_trading/kis_vault.enc` 가 없을 때 새로 만들어져 암호화되며, 같은 자격증명으로 폼이 다시 채워집니다.
- 다음 실행부터는 같은 `.env`(보안키)와 볼트 파일이 있으면 기동 시 자동으로 폼에 로드합니다(`AST_KIS_AUTOLOAD_VAULT=0` 으로 끔).
- **앱 → 설정…** 은 시작 프로필(paper/live)과 동일하게 볼트에 한 번에 쓸 때 동일 규칙이 적용됩니다. 시작 프로필은 `~/.auto_stock_trading/gui_settings.json` 에 저장됩니다.

## 저장소 공개 여부

- **공개 저장소**: `kis_vault.enc` 도 커밋하지 않는 것이 안전(브루트·키 유출 가정 시 위험).  
- 비공개 팀 레포만 암호문 커밋을 선택할 수 있음 — 그래도 마스터 키는 **절대** git 에 넣지 않는다.

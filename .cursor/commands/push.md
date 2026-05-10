---
description: 변경사항 검증·커밋 후 origin(main)으로 푸시 (충돌·분기 포함 일괄 처리)
---

# GitHub 푸시 (/push)

사용자는 Git/GitHub 워크플로우를 채팅 한 번으로 끝낸다. **불필요한 확인 질문은 하지 말고**, 아래 순서대로 실행한다. 작업 디렉터리는 **이 프로젝트 저장소 루트**(워크스페이스 루트 = `auto_stock_trading`)로 간주한다.

## 1. 현재 상태

- `git status -sb`
- 브랜치가 `main`이 아니면, 원격 설정을 확인하고 **기본은 `main`에 반영**: 필요하면 사용자가 다른 브랜치에서 작업 중인지 로그 한 줄만 맥락에서 판단해 `main`에 머지할지 해당 브랜치만 푸시할지 결정한다. 모호하면 **`main`** 을 우선한다.
- 원격 확인: `git remote -v` (보통 `origin`, URL은 출력에 노출하지 말 것)

## 2. 테스트·린트 (가능하면)

- `pyproject.toml` 과 `tests/` 가 있으면: `ruff check packages tests` · `ruff format --check packages tests` · `pytest -q` 를 **가능한 범위에서** 실행한다. 실패 시 푸시 전에 고친 뒤 다시 돌린다.
- 환경이 없으면 `pip install -e ".[dev,ml]"` 등으로 맞춘 뒤 재시도한다.

## 3. 커밋

- 추적되지 않은 변경·수정이 있으면 `git add -A` 후 **의미 있는 한 줄 메시지**로 커밋한다. (예: `fix: …`, `feat: …`, `chore: …`)
- 변경이 없고 이미 깨끗하면 커밋 단계는 생략한다.

## 4. 원격과 맞추기

- `git fetch origin`
- 로컬이 `origin/main`보다 뒤처져 있으면:
  - **우선** `git pull --rebase origin main` 로 맞춘다.
  - rebase 충돌이 나면 파일을 해결하고 `git rebase --continue` 까지 완료한다.
  - **`merge-base`가 없거나** 단순 pull이 무관 히스토리로 거절되면, 이전 세션처럼 `git merge origin/main --allow-unrelated-histories` 로 병합 시도 후 충돌 해결·커밋한다.
- 다른 브랜치를 푸시하는 경우에는 해당 원격 브랜치 기준으로 동일 원칙을 적용한다.

## 5. 푸시

- `git push origin main` (또는 현재 작업 브랜치)
- **SSH 실패**(`Permission denied (publickey)`)면: 키 등록 여부를 한 줄로 안내하고, 사용자 로컬에서 SSH 설정이 필요함을 짧게 알린다. 토큰·키 본문은 채팅에 쓰지 않는다.

## 6. 마무리 응답

- 성공 시: 브랜치명, 커밋 해시(짧게), `git push` 결과 요약만 한국어로 짧게 전달한다.
- 비밀(API 키, URL에 포함된 토큰, 개인키)은 절대 붙여넣지 않는다.

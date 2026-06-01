---
description: 빌드·회귀 테스트·(/push 포함) 원격 반영 후 릴리스 노트 생성 및 GitHub Release 생성·태그 푸시
---

# 릴리스 (/release)

**사용자 확인 질문 없이** 이 저장소 루트에서 아래 순서 전체를 끝낸다. (`/push` 절차를 포함하되, 릴리스 전용 검증과 GitHub Release 단계까지 수행.)

## 선행 요건

- `gh`(GitHub CLI)가 설치되어 있고 `gh auth status` 로 계정 로그인됨일 것. 미설치/미로그인이면 가능한 한 `brew install gh` 및 `gh auth login`까지 안내 후, API 토큰은 채팅에 쓰지 않는다.
- SSH 또는 HTTPS로 `git push` 가능한 상태(이전 세션처럼 `origin` 의 `main`).

## 1. 종속 설치 및 품질 검사 (회귀)

- 가상환경이 없거나 불확실하면: `pip install --upgrade pip` 후 **`pip install -e ".[dev,ml,gui]"`** (실패하면 최소 **`[dev,ml]`** 까지).
- **전역 린트·단위 테스트**: `make regress` (= `lint` + `test`).
- **ML 간이 회귀 (CI ml-smoke와 동일)·아티팩트 빌드**:
  - `make smoke-ml`
  - 실패 시 고치고 다시 통과할 때까지 반복한다.
- **패키지 빌드 (sdist + wheel)**:
  - `make build-dist` (내부적으로 `python -m build`; `dist/` 생성·검증)
  - 빌드 실패 시 `pyproject.toml` / 패키지 메타 수정 후 재시도.
- (선택) **데스크톱 프리즈 로컬 스모크**(`doc/09-distribution-deliverables.md` 참고): `pip install -e ".[freeze,gui]"` 후 `make freeze-desktop`(해당 OS에서만 ZIP/DMG 또는 ZIP 생성 성공까지 확인).

## 2. 버전 및 태그 정책

- **`pyproject.toml` 의 `[project]` `version`** 을 신뢰원으로 삼고, 새 Git 태그는 **`v{version}`** (예: `0.2.4` → `v0.2.4`).
- **`git fetch origin --tags`**
- **이미 `v{version}` 태그가 로컬 또는 원격에 있으면**: 반드시 **`version` 을 올린 뒤**(보통 patch +1) 커밋하고 다시 1단계 회귀를 돌린다. (중복 태그·Release 방지)
- 태그는 **릴리스 노트 생성·푸시 직전**에 붙인다(아래 4–5단계).

## 3. 릴리스 히스토리(자동) 생성

- 저장소 루트에서:
  - `python scripts/make_release_notes.py -o .release_notes.md`
- 스크립트가 **stderr 로 “tag v… already exists” 경고와 exit code 2** 를 내면 → 2단계로 돌아가 `version` 올리고 다시 실행.
- 생성된 **`.release_notes.md`** 의 본문이 GitHub Release 설명으로 그대로(또는 요약 추가 없이 기본적으로 그대로) 올라가야 한다.

## 4. `/push`와 동일: 커밋·동기화·푸시

- **`.cursor/commands/push.md` 의 1–6단계 전체**를 그대로 수행한다(상태·린트/테스트는 이미 1단계에서 강화했으므로, 중복되는 `pytest`/`ruff`는 생략 가능하나 **커밋·fetch·rebase/merge·`git push origin main`** 은 반드시 끝낸다).
- 변경 사항이 남아 있으면 `git add -A` 후 커밋 메시지 예: `chore(release): vX.Y.Z` 또는 변경 요약.

## 5. 어노테이션 태그 및 원격 게시

- `pyproject.toml` 의 `version = "X.Y.Z"` 에서 `X.Y.Z` 를 읽고 **`GIT_TAG=vX.Y.Z`** 로 정한다.
- `git tag -l "$GIT_TAG"` 및 `git ls-remote --tags origin "refs/tags/$GIT_TAG"` 로 **이미 존재하는지** 확인한다.
- 없을 때만:
  - `git tag -a "$GIT_TAG" -m "release $GIT_TAG"`
  - `git push origin "$GIT_TAG"`

## 6. GitHub Release 생성

- `gh release create "$GIT_TAG" --title "auto-stock-trading $GIT_TAG" --notes-file .release_notes.md`
- 이미 Release가 있다면 종료 상태만 요약해서 사용자에게 알리고 재실행하지 않거나, `--clobber`/삭제 여부는 **사용자가 명시했을 때만** 사용한다.
- **비밀·토큰·URL 내 시크릿**은 채팅과 로그에 남기지 않는다.
- 선택: `dist/*`(Python 패키지) 업로드가 필요하면 같은 명령에 `dist/*.tar.gz dist/*.whl` 등 패턴 추가(파일 존재할 때만).
- **데스크톱 실행 파일 패키지**는 같은 태그 푸시로 **`.github/workflows/desktop-artifacts.yml`** 가 Win/mac 아티팩트를 Actions에 올린다. 마무리 응답에 해당 워크플로 실행 페이지를 함께 안내한다(사용자가 ZIP/DMG/선택 시 Setup.exe를 내려받을 수 있게).
- **`android-apk.yml`** 같은 태그로 **Android Debug APK**(zip)·아티팩트 업로드를 트리거한다. 기능은 레포 안내 문서 참고.[09-distribution-deliverables.md](../../doc/09-distribution-deliverables.md)
- **SMTP·APK 메일**: `today_digest.mjs`(오늘의 다이제스트) 과 동일하게 **`GOOGLE_EMAIL` + `GOOGLE_APP_PASSWORD`** 를 쓸 수 있다(GitHub에서는 Actions secrets). 채워지면 **`android-apk.yml`** 에서 빌드 후 자동 메일까지 시도(없으면 스킵). 로컬은 `scripts/send_android_zip_email.sh` · Himalaya `scripts/setup_himalaya_gmail.sh`.

## 7. 마무리 (한국어 짧게)

- 적용 버전 태그, GitHub Release URL, `desktop-artifacts`·`android-apk` 워크플로 결과(있다면), 로컬 `make release-check`·`build-dist` 성공 여부를 요약한다.

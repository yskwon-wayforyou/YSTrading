# 05 — 운영·CI/CD·MLOps

## 1. GitHub Actions (필수 잡)

- **lint**: `ruff check`, `ruff format --check`
- **test**: `pytest` (unit, contract, integration mock만; **실계좌 호출 금지**)
- 트리거: `push`/`pull_request` — `main` (및 설정 브랜치)

ML 무거운 의존성 잡은 **별 workflow** 또는 `workflow_dispatch` 로 분리 가능.

## 2. 시크릿 정책

- 저장소 시크릿: **모의투자용만** 허용 (nightly 스모크 시). 실계좌 키는 **절대 GitHub에 두지 않음**.
- 로컬: `.env` 는 gitignore, `.env.example` 에 키 이름만 기재.

## 3. Python·의존성

- 앱 본체: 루트 `pyproject.toml` + `[project.optional-dependencies] ml = [...]`
- ML 재현성: `requirements-ml.in` → `requirements-ml.lock` ([08](08-opensource-and-data-sources.md))
- (선택) `scripts/check_ml_lock_matches_doc.py`: lock 해시와 doc/08 표 동기 검증 — 구현 backlog.

## 4. 아티팩트

### 4.1 Python 패키지·모델

- `python -m build` → sdist/wheel (패키지 레지스트리 또는 Release asset).
- 모델: Git LFS 또는 Release asset; 실험 메타는 MLflow 또는 JSON 로그.

### 4.2 데스크톱 설치 산출물 (단계 D)

Windows **실행 파일 + 설치 프로그램**(Inno Setup), macOS **`.app`/ZIP·DMG** 정의 및 CI 경로는 **[09-distribution-deliverables.md](09-distribution-deliverables.md)** 를 단일 근거로 한다.

| 워크플로 | 역할 |
|----------|------|
| `ci.yml` | lint/test/ML 스모크 |
| `desktop-artifacts.yml` | 태그 `v*.*.*` 또는 `workflow_dispatch` 시 Win/mac PyInstaller 번들 및 아카이브 |
| `android-apk.yml` | 태그 또는 `workflow_dispatch` 시 Gradle Debug APK → `AutoStockTrader-android-debug.apk.zip` 아티팩트 |
| 릴리스 커맨드 | [.cursor/commands/release.md](../.cursor/commands/release.md) — GitHub Release 본문 + (선택) 바이너리 첨부 |

로컬 스모크: `pip install -e ".[freeze,gui]"` 후 `python scripts/build_desktop_bundle.py`.

## 5. 분기별 작업

- `requirements-ml.lock` 재생성
- [doc/08-opensource-and-data-sources.md](08-opensource-and-data-sources.md) 직접 의존성 표 갱신·라이선스 diff 검토

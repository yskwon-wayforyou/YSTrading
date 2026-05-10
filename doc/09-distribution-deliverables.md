# 09 — 배포 산출물 (Windows · macOS · Android APK)

## 1. 목표 산출물

| 플랫폼 | 1차 산출물 (CI/CD·자동화) | 2차 산출물 (상용 패키징·코드 서명 권장) |
|--------|---------------------------|-----------------------------------------|
| **Windows** | PyInstaller **`onedir`** 번들 압축 **`AutoStockTrader-Windows-amd64.zip`** | **설치 프로그램** (Inno Setup 등)으로 빌드한 **`*.exe` 인스톨러** — 시작 메뉴·제거 프로그램·설치 경로 사용자 선택 |
| **macOS** | 동일 빌드로 생성된 **`AutoStockTrader.app`** 을 포함한 **`AutoStockTrader-macOS-universal.zip`** 또는 단일 **`DMG`** (읽기 전용 마운트) | **코드 서명 + 공증(notarization)** 된 **`.dmg` / `.pkg`** (Gatekeeper 통과 목적; Apple Developer 프로그램 필요) |
| **Android** | GitHub Actions로 **`assembleDebug`** → **`AutoStockTrader-android-debug.apk.zip`** (APK 하나를 zip 한 파일) 업로드 | **Play 업로드·AAB·앱 서명**(keystore) 는 별도; 현재 빌드는 **Kotlin 안내 셸** — PySide MVP와 기능 동일 아님([packaging/android-app/README.md](../packaging/android-app/README.md)) |

**공통**:

- 진입점: 콘솔 스크립트 `stock-gui` 와 동일하게 **`gui_desktop.main:main`** (패키지 런처: `python -m gui_desktop`).
- **ML / sklearn**: 기본 PyInstaller 번들은 **`joblib` 지연 로드**로 정적 분석 시 **scikit-learn 미포함**(용량 최적화). 같은 PC에 Python/가상환경으로 `pip install -e ".[ml]"` 한 뒤 별도 학습·아티팩트를 쓰는 흐름을 가정한다. **GUI에서 데모 학습·파이프라인 추론을 단일 EXE에 포함**하려면 별도 “full-ml” 빌드 스펙(의존성·`hidden-import` 확장) 이 필요하다([04-data-and-ml.md](04-data-and-ml.md)).
- **버전 정합**: **`pyproject.toml` 의 `version`** 과 `packaging/windows/AutoStockTrader.iss` 의 `#define MyAppVersion` 을 릴리스마다 동일하게 맞춘다.

## 2. 기술 스택 요약

| 구분 | 선택 | 비고 |
|------|------|------|
| Python 프리즈 | **PyInstaller** | PySide6 훅·`collect-submodules` 로 `kis_core`·플러그인 탐색 |
| Windows 설치 형식 | **Inno Setup** 스크립트 (`packaging/windows/`) | CI에서 `ISCC.exe` 또는 로컬 설치 후 빌드 |
| macOS 디스크 이미지 | **`hdiutil create`** 또는 `create-dmg` | CI macOS 러너에서 생성; 최소 DMG 플로우는 문서·워크플로에 반영 |
| Android | **Gradle 8.x + JDK 17 + SDK 34** (`platforms;android-34`, `build-tools;34.0.0`) | 워크플로 `android-apk.yml`; 래퍼 없이 `gradle/actions/setup-gradle` |

## 3. 디렉터리·스크립트

| 경로 | 역할 |
|------|------|
| `packages/gui_desktop/__main__.py` | `python -m gui_desktop` / PyInstaller 엔트리 |
| `scripts/build_desktop_bundle.py` | PyInstaller 인보케이션, OS별 후처리 호출 후 `dist/export/` 에 정리 |
| `packaging/windows/AutoStockTrader.iss` | Inno Setup — PyInstaller 출력 폴더를 설치 프로그램으로 묶음 (로컬·CI 선택) |
| `packaging/android-app/` | Android Gradle 프로젝트 (네이티브 셸 MVP) → Debug APK |

`pyproject.toml` 의 **`[freeze]`** optional-dependencies에 PyInstaller 버전 고정 ([05](05-ops-cicd-mlops.md)).

## 4. 파이프라인 (설계)

```mermaid
flowchart LR
  subgraph ci [GitHub Actions]
    Win[Windows job]
    Mac[macOS job]
    Art[Artifacts / Release upload]
  end
  subgraph build [Freeze]
    PI[PyInstaller]
    ZIP[ZIP archive]
    DMG[DMG optional]
    ISCC[Inno Setup optional]
  end
  subgraph adb [Android CI]
    Gradle[Gradle assembleDebug]
    ApkZip[APK zip]
  end
  Src[Source checkout] --> PI
  PI --> ZIP
  PI --> DMG
  PI --> ISCC
  Win --> Art
  Mac --> Art
  Src --> Gradle
  Gradle --> ApkZip
  ApkZip --> Art
```

- **태그 트리거** (`v*.*.*`) 또는 **`workflow_dispatch`**: 두 OS에서 병렬 빌드.
- PR 기본 브랜치에서는 선택적으로 생략(분 단위 크레딧·시간 절약) 또는 `paths` 필터 적용 가능.

## 5. 테스트·품질

- **린트·단위 테스트**: 기존 `test` 잡 유지 ([06-testing-strategy.md](06-testing-strategy.md)).
- **프리즈 스모크(수동 또는 nightly)**: 빌드 산출물 실행 후 타임아웃·크래시만 확인 — 실 KIS 호출 불필요.
- 코드 서명·공증 단계는 [07-security-and-uat.md](07-security-and-uat.md) UAT 테이블에 연계한다.

## 6. 사용자 데이터 경로

- 동일 버전이라도 패키지 내부에 설정을 쓰지 않고 **`~/.auto_stock_trading` (각 OS 사용자 홈 하위)** 를 사용한다 (현재 GUI `UiPrefs` 정책과 일치).
- 업데이트 설치 시에도 해당 디렉터리는 유지되도록 Inno/DMG 패키지는 **설치 경로만** 덮어쓴다.

## 7. 보안·라이선스

- Inno/PyInstaller 산출물에 **파이썬·Qt·종속 패키지** 라이선스 고지 포함 — 상세 출처 표는 [08-opensource-and-data-sources.md](08-opensource-and-data-sources.md).

## 8. 관련 문서

- 로드맵 단계 반영: [01-requirements.md](01-requirements.md) §7
- 릴리스 노트·GitHub Release: [.cursor/commands/release.md](../.cursor/commands/release.md) 및 [05](05-ops-cicd-mlops.md)

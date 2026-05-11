# Android APK (모바일 기능 셸)

데스크톱 MVP(PySide/KIS 로직)과 **별도 바이너리**입니다. APK는 Kotlin `MainActivity`에서 WebView를 띄우고, Chaquopy로 `packages/ast_mobile`의 로컬 서버를 실행해 같은 `kis_core` 기반 기능을 제공합니다.

포함 범위:

- KIS 연결 확인
- 통합잔고 조회
- REST 현재가 조회
- 지정가 매수·매도 요청(실전 프로필은 확인 필요)
- 당일/기간 주문·체결 조회
- Fernet 키·paper/live 앱키 볼트 저장/로드
- 활동 로그 조회·JSONL 내보내기

비포함 범위:

- PySide6 데스크톱 전체 탭 UI
- pykrx/차트/ML 학습 등 무거운 데스크톱 전용 기능
- 실시간 WebSocket 호가

## CI

저장소 루트에서 GitHub Actions **Android APK** 워크플로(`android-apk.yml`)가 Android JVM 테스트(`testDebugUnitTest`)를 통과한 뒤 Debug APK를 생성하고 **`AutoStockTrader-android-debug.apk.zip`** 아티팩트 및 릴리스 첨부파일로 업로드합니다.

## 로컬 (선택)

JDK 17, Android SDK 필요. 레포의 `gradle wrapper` 미포함 상태에서 CI는 Gradle 8.x를 설치해 빌드합니다. 로컬에서 동일하게 하려면:

```bash
# SDK ANDROID_HOME 설정 후
echo "sdk.dir=$ANDROID_SDK_ROOT" > local.properties
gradle testDebugUnitTest -PversionName=0.1.x
gradle assembleDebug -PversionName=0.1.x
```

자세한 위험 요약은 [doc/09-distribution-deliverables.md](../../doc/09-distribution-deliverables.md)·[doc/10-operational-notes-ko.md](../../doc/10-operational-notes-ko.md).

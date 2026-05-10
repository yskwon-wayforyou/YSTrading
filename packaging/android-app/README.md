# Android APK (셸 앱)

데스크톱 MVP(PySide/KIS 로직)과 **별도 바이너리**입니다. 현재 빌드는 **재료·연동 진행 상태를 안내하는 네이티브 화면**만 포함합니다(Kotlin + AndroidX).

## CI

저장소 루트에서 GitHub Actions **Android APK** 워크플로(`android-apk.yml`)가 Debug APK 생성 후 **`AutoStockTrader-android-debug.apk.zip`** 아티팩트로 업로드합니다.

## 로컬 (선택)

JDK 17, Android SDK 필요. 레포의 `gradle wrapper` 미포함 상태에서 CI는 Gradle 8.x를 설치해 빌드합니다. 로컬에서 동일하게 하려면:

```bash
# SDK ANDROID_HOME 설정 후
echo "sdk.dir=$ANDROID_SDK_ROOT" > local.properties
gradle assembleDebug -PversionName=0.1.x
```

## 다음 단계(연동 방향)

- KIS 호출 전용 Thin REST 클라이언트 또는 OpenAPI codegen Kotlin.
- 또는 WebView 내 자체 Hosted UI는 보안·쿠키에 유의.

자세한 위험 요약은 [doc/09-distribution-deliverables.md](../../doc/09-distribution-deliverables.md)·[doc/10-operational-notes-ko.md](../../doc/10-operational-notes-ko.md).

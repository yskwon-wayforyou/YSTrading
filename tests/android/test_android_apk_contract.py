"""Android APK가 빈 Activity가 아니라 모바일 기능 셸을 포함하는지 검증."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ANDROID_APP = ROOT / "packaging" / "android-app" / "app"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_main_activity_bootstraps_mobile_webview_server() -> None:
    src = _read(ANDROID_APP / "src/main/java/org/autostocktrading/shell/MainActivity.kt")

    assert "WebView(this)" in src
    assert "Python.start(AndroidPlatform(this))" in src
    assert "ast_mobile.android_entry" in src
    assert "waitForLocalServer(8765" in src
    assert "http://127.0.0.1:8765/" in src
    assert "statusHtml(" in src


def test_android_build_syncs_python_mobile_packages() -> None:
    gradle = _read(ANDROID_APP / "build.gradle.kts")
    layout = _read(ANDROID_APP / "src/main/res/layout/activity_main.xml")

    assert 'id("com.chaquo.python")' in gradle
    assert 'abiFilters += listOf("arm64-v8a", "x86_64")' in gradle
    assert "armeabi-v7a" not in gradle
    assert "constraintlayout" not in gradle.lower()
    assert "ConstraintLayout" not in layout
    assert 'Regex("merge.*PythonSources")' in gradle
    assert 'dependsOn("syncPythonPackages")' in gradle
    for package in ("kis_core", "event_store", "addons", "ast_mobile", "gui_desktop"):
        assert f'pkg("{package}")' in gradle
    for dep in ("anyio<4.12", "pycparser<3", "httpx", "cryptography", "eval-type-backport"):
        assert f'install("{dep}' in gradle


def test_mobile_static_ui_exposes_trading_features() -> None:
    html = _read(ROOT / "packages" / "ast_mobile" / "static" / "index.html")

    for token in (
        "KIS Trader — Android",
        "매매·주문",
        "시세",
        "뉴스·공시",
        "주문조회",
        "설정·볼트",
        "진단기록",
        "btn_ping",
        "btn_bal",
        "btn_symbol",
        "btn_quote",
        "btn_news",
        "btn_dart",
        "btn_ccld",
        "btn_buy",
        "btn_sell",
        "btn_vault_save",
        "btn_events_export",
        "/api/symbols",
        "/api/news",
        "/api/dart",
        "/api/order",
        "/api/ccld",
    ):
        assert token in html


def test_android_release_workflow_runs_unit_tests_before_assemble() -> None:
    workflow = _read(ROOT / ".github" / "workflows" / "android-apk.yml")
    test_pos = workflow.index("testDebugUnitTest")
    assemble_pos = workflow.index("assembleDebug")

    assert test_pos < assemble_pos
    assert "Attach Android binaries to GitHub Release" in workflow

package org.autostocktrading.shell

import java.io.File
import org.junit.Assert.assertTrue
import org.junit.Test

class AndroidProjectContractTest {
    private fun repoRoot(): File {
        var dir = File(System.getProperty("user.dir") ?: ".").canonicalFile
        var depth = 0
        while (depth < 8) {
            if (File(dir, "packages/ast_mobile/static/index.html").isFile) {
                return dir
            }
            dir = dir.parentFile ?: break
            depth += 1
        }
        throw AssertionError("repo root not found from ${System.getProperty("user.dir")}")
    }

    private fun readRepo(path: String): String = File(repoRoot(), path).readText(Charsets.UTF_8)

    @Test
    fun mainActivityBootstrapsChaquopyWebViewServer() {
        val src = readRepo("packaging/android-app/app/src/main/java/org/autostocktrading/shell/MainActivity.kt")

        assertTrue(src.contains("WebView(this)"))
        assertTrue(src.contains("Python.start(AndroidPlatform(this))"))
        assertTrue(src.contains("ast_mobile.android_entry"))
        assertTrue(src.contains("waitForLocalServer(8765"))
        assertTrue(src.contains("http://127.0.0.1:8765/"))
        assertTrue(src.contains("statusHtml("))
    }

    @Test
    fun apkBundlesMobileFeatureUiAssets() {
        val html = readRepo("packages/ast_mobile/static/index.html")
        val required = listOf(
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
        )

        required.forEach { token ->
            assertTrue("missing mobile UI token: $token", html.contains(token))
        }
    }

    @Test
    fun gradleSyncsPythonCoreIntoApk() {
        val gradle = readRepo("packaging/android-app/app/build.gradle.kts")
        val layout = readRepo("packaging/android-app/app/src/main/res/layout/activity_main.xml")

        assertTrue(gradle.contains("id(\"com.chaquo.python\")"))
        assertTrue(gradle.contains("abiFilters += listOf(\"arm64-v8a\", \"x86_64\")"))
        assertTrue(!gradle.contains("armeabi-v7a"))
        assertTrue(!gradle.lowercase().contains("constraintlayout"))
        assertTrue(!layout.contains("ConstraintLayout"))
        assertTrue(gradle.contains("Regex(\"merge.*PythonSources\")"))
        assertTrue(gradle.contains("dependsOn(\"syncPythonPackages\")"))
        assertTrue(gradle.contains("pkg(\"kis_core\")"))
        assertTrue(gradle.contains("pkg(\"event_store\")"))
        assertTrue(gradle.contains("pkg(\"ast_mobile\")"))
        assertTrue(gradle.contains("pkg(\"gui_desktop\")"))
        assertTrue(gradle.contains("install(\"anyio<4.12\")"))
        assertTrue(gradle.contains("install(\"pycparser<3\")"))
        assertTrue(gradle.contains("install(\"httpx>=0.27\")"))
        assertTrue(gradle.contains("install(\"cryptography>=42\")"))
    }
}

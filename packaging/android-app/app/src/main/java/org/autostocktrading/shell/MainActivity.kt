package org.autostocktrading.shell

import android.os.Bundle
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.appcompat.app.AppCompatActivity
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import java.net.InetSocketAddress
import java.net.Socket

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val wv = WebView(this)
        setContentView(wv)
        wv.settings.javaScriptEnabled = true
        wv.settings.domStorageEnabled = true
        wv.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean = false
        }
        wv.loadDataWithBaseURL(null, statusHtml("모바일 기능 서버를 준비 중입니다."), "text/html", "utf-8", null)

        try {
            if (!Python.isStarted()) {
                Python.start(AndroidPlatform(this))
            }
            val prefs = getSharedPreferences("ast_mobile", MODE_PRIVATE)
            val vaultKey = prefs.getString("fernet_key", null)
            Python.getInstance().getModule("ast_mobile.android_entry").callAttr(
                "bootstrap",
                filesDir.absolutePath,
                vaultKey,
            )
            if (waitForLocalServer(8765, 60, 50)) {
                wv.loadUrl("http://127.0.0.1:8765/")
            } else {
                wv.loadDataWithBaseURL(
                    null,
                    statusHtml("로컬 기능 서버가 제 시간 안에 응답하지 않았습니다. 앱을 다시 실행해 주세요."),
                    "text/html",
                    "utf-8",
                    null,
                )
            }
        } catch (exc: Throwable) {
            wv.loadDataWithBaseURL(null, statusHtml("모바일 기능 초기화 실패: ${exc.message ?: exc.javaClass.simpleName}"), "text/html", "utf-8", null)
        }
    }

    private fun waitForLocalServer(port: Int, attempts: Int, delayMs: Long): Boolean {
        repeat(attempts) {
            try {
                Socket().use { s ->
                    s.connect(InetSocketAddress("127.0.0.1", port), 300)
                }
                return true
            } catch (_: Exception) {
                Thread.sleep(delayMs)
            }
        }
        return false
    }

    private fun statusHtml(message: String): String {
        val safe = message
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        return """
            <!doctype html>
            <html lang="ko">
              <head>
                <meta charset="utf-8">
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <style>
                  body { margin:0; padding:24px; background:#0f1419; color:#e6edf3; font-family:sans-serif; }
                  .card { border:1px solid #30363d; border-radius:12px; padding:18px; background:#161b22; }
                  h1 { font-size:1.15rem; margin:0 0 10px; }
                  p { color:#8b949e; line-height:1.5; }
                </style>
              </head>
              <body>
                <div class="card">
                  <h1>Auto Stock Trader Android</h1>
                  <p>$safe</p>
                </div>
              </body>
            </html>
        """.trimIndent()
    }
}

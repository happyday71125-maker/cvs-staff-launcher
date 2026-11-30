package com.cvs.stafflauncher

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.drawable.BitmapDrawable
import android.graphics.drawable.Drawable
import android.media.AudioAttributes
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.Uri
import android.os.BatteryManager
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.print.PrintAttributes
import android.print.PrintManager
import android.provider.MediaStore
import android.provider.Settings
import android.speech.tts.TextToSpeech
import android.util.Base64
import android.view.WindowManager
import android.webkit.JavascriptInterface
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.core.content.FileProvider
import androidx.core.util.Consumer
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.File
import java.text.Collator
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class MainActivity : AppCompatActivity() {

    private lateinit var webView: WebView
    private var filePathCallback: ValueCallback<Array<Uri>>? = null
    private var cameraPhotoUri: Uri? = null
    private var ttsEngine: TextToSpeech? = null
    @Volatile
    private var ttsReady: Boolean = false
    @Volatile
    private var cachedAppsJson: String? = null

    private val fileChooserLauncher = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        val callback = filePathCallback ?: return@registerForActivityResult
        var results: Array<Uri>? = null

        if (result.resultCode == Activity.RESULT_OK) {
            val dataUri = result.data?.data
            if (dataUri != null) {
                results = arrayOf(dataUri)
            } else if (cameraPhotoUri != null) {
                results = arrayOf(cameraPhotoUri!!)
            }
        }
        callback.onReceiveValue(results)
        filePathCallback = null
        cameraPhotoUri = null
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        requestRuntimePermissions()
        initForegroundTts()

        webView = WebView(this)
        setContentView(webView)

        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            databaseEnabled = true
            allowFileAccess = true
            allowContentAccess = true
            @Suppress("DEPRECATION")
            allowFileAccessFromFileURLs = true
            @Suppress("DEPRECATION")
            allowUniversalAccessFromFileURLs = true
            cacheMode = WebSettings.LOAD_DEFAULT
            mediaPlaybackRequiresUserGesture = false
            useWideViewPort = true
            loadWithOverviewMode = true
        }

        webView.addJavascriptInterface(AndroidBridge(), "AndroidBridge")

        webView.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(
                view: WebView?,
                request: WebResourceRequest?
            ): Boolean {
                val url = request?.url?.toString() ?: return false
                if (url.startsWith("http://") || url.startsWith("https://")) {
                    try {
                        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
                    } catch (_: Exception) {
                        Toast.makeText(this@MainActivity, "외부 링크를 열 수 없습니다.", Toast.LENGTH_SHORT).show()
                    }
                    return true
                }
                return false
            }
        }

        webView.webChromeClient = object : WebChromeClient() {
            override fun onShowFileChooser(
                webView: WebView?,
                filePathCallback: ValueCallback<Array<Uri>>?,
                fileChooserParams: FileChooserParams?
            ): Boolean {
                this@MainActivity.filePathCallback?.onReceiveValue(null)
                this@MainActivity.filePathCallback = filePathCallback

                try {
                    val chooserIntent = createCameraAndGalleryChooser()
                    fileChooserLauncher.launch(chooserIntent)
                } catch (_: Exception) {
                    this@MainActivity.filePathCallback?.onReceiveValue(null)
                    this@MainActivity.filePathCallback = null
                    Toast.makeText(this@MainActivity, "카메라 또는 갤러리를 열 수 없습니다.", Toast.LENGTH_SHORT).show()
                    return false
                }
                return true
            }
        }

        webView.loadUrl("file:///android_asset/www/index.html")

        addOnNewIntentListener(Consumer { newIntent ->
            setIntent(newIntent)
            if (::webView.isInitialized) {
                webView.evaluateJavascript("window.onAndroidHomePressed && window.onAndroidHomePressed();", null)
            }
        })

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                webView.evaluateJavascript("window.handleAndroidBack && window.handleAndroidBack();") { _ ->
                    // 홈 런처 모드에서는 실수로 앱이 종료되지 않도록 메인 유지
                }
            }
        })
    }

    private fun initForegroundTts() {
        ttsEngine = TextToSpeech(applicationContext) { status ->
            if (status == TextToSpeech.SUCCESS) {
                ttsEngine?.language = Locale.KOREAN
                ttsEngine?.setSpeechRate(0.96f)
                ttsEngine?.setAudioAttributes(
                    AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_ALARM)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                        .build()
                )
                ttsReady = true
            }
        }
    }

    override fun onResume() {
        super.onResume()
        if (::webView.isInitialized) {
            webView.evaluateJavascript("window.onAndroidResume && window.onAndroidResume();", null)
        }
    }

    override fun onDestroy() {
        try {
            ttsEngine?.stop()
            ttsEngine?.shutdown()
        } catch (_: Exception) {
        }
        super.onDestroy()
    }

    private fun requestRuntimePermissions() {
        val perms = mutableListOf(Manifest.permission.CAMERA)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            perms.add(Manifest.permission.POST_NOTIFICATIONS)
        }
        val missing = perms.filter {
            ContextCompat.checkSelfPermission(this, it) != PackageManager.PERMISSION_GRANTED
        }
        if (missing.isNotEmpty()) {
            ActivityCompat.requestPermissions(this, missing.toTypedArray(), 200)
        }
    }

    private fun createCameraAndGalleryChooser(): Intent {
        val photoDir = File(cacheDir, "photos").apply { mkdirs() }
        val timeStamp = SimpleDateFormat("yyyyMMdd_HHmmss", Locale.KOREA).format(Date())
        val photoFile = File(photoDir, "CVS_${timeStamp}.jpg")
        cameraPhotoUri = FileProvider.getUriForFile(
            this,
            "${applicationContext.packageName}.fileprovider",
            photoFile
        )

        val captureIntent = Intent(MediaStore.ACTION_IMAGE_CAPTURE).apply {
            putExtra(MediaStore.EXTRA_OUTPUT, cameraPhotoUri)
            addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }

        val galleryIntent = Intent(Intent.ACTION_GET_CONTENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "image/*"
        }

        return Intent(Intent.ACTION_CHOOSER).apply {
            putExtra(Intent.EXTRA_INTENT, galleryIntent)
            putExtra(Intent.EXTRA_TITLE, "업무 인증 사진 촬영 또는 선택")
            putExtra(Intent.EXTRA_INITIAL_INTENTS, arrayOf(captureIntent))
        }
    }

    private fun drawableToBase64(drawable: Drawable): String {
        return try {
            val size = 72
            val bitmap = if (drawable is BitmapDrawable && drawable.bitmap != null) {
                Bitmap.createScaledBitmap(drawable.bitmap, size, size, true)
            } else {
                val bmp = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888)
                val canvas = Canvas(bmp)
                drawable.setBounds(0, 0, size, size)
                drawable.draw(canvas)
                bmp
            }
            val stream = ByteArrayOutputStream()
            bitmap.compress(Bitmap.CompressFormat.PNG, 85, stream)
            "data:image/png;base64," + Base64.encodeToString(stream.toByteArray(), Base64.NO_WRAP)
        } catch (_: Exception) {
            ""
        }
    }

    private fun buildInstalledAppsJson(): String {
        val pm = packageManager
        val mainIntent = Intent(Intent.ACTION_MAIN, null).apply {
            addCategory(Intent.CATEGORY_LAUNCHER)
        }
        val resolveList = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            pm.queryIntentActivities(mainIntent, PackageManager.ResolveInfoFlags.of(0L))
        } else {
            @Suppress("DEPRECATION")
            pm.queryIntentActivities(mainIntent, 0)
        }

        val seenPackages = HashSet<String>()
        val items = mutableListOf<Triple<String, String, String>>()
        for (info in resolveList) {
            val pkg = info.activityInfo?.packageName ?: continue
            if (pkg == packageName || !seenPackages.add(pkg)) continue
            val label = info.loadLabel(pm)?.toString()?.trim().orEmpty().ifEmpty { pkg }
            val iconBase64 = try {
                drawableToBase64(info.loadIcon(pm))
            } catch (_: Exception) {
                ""
            }
            items.add(Triple(pkg, label, iconBase64))
        }

        val collator = Collator.getInstance(Locale.KOREA)
        items.sortWith { a, b -> collator.compare(a.second, b.second) }

        val arr = JSONArray()
        for ((pkg, label, icon) in items) {
            arr.put(JSONObject().apply {
                put("packageName", pkg)
                put("label", label)
                put("icon", icon)
            })
        }
        return arr.toString()
    }

    inner class AndroidBridge {
        @JavascriptInterface
        fun printPage(jobName: String) {
            runOnUiThread {
                val printManager = getSystemService(Context.PRINT_SERVICE) as PrintManager
                val adapter = webView.createPrintDocumentAdapter(jobName)
                printManager.print(jobName, adapter, PrintAttributes.Builder().build())
            }
        }

        @JavascriptInterface
        fun setKeepScreenOn(enable: Boolean) {
            runOnUiThread {
                if (enable) {
                    window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                } else {
                    window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                }
            }
        }

        @JavascriptInterface
        fun scheduleAlarm(id: Int, hour: Int, minute: Int, title: String, message: String) {
            AlarmScheduler.saveAndSchedule(
                this@MainActivity,
                AlarmScheduler.AlarmSpec(
                    id = id,
                    hour = hour,
                    minute = minute,
                    title = title,
                    message = message
                )
            )
        }

        @JavascriptInterface
        fun scheduleAlarmJson(specJson: String) {
            try {
                val obj = JSONObject(specJson)
                val spec = AlarmScheduler.AlarmSpec(
                    id = obj.getInt("id"),
                    hour = obj.getInt("hour"),
                    minute = obj.getInt("minute"),
                    title = obj.optString("title", "편의점 업무 알림"),
                    message = obj.optString("message", "예정된 업무를 확인해 주세요."),
                    ttsEnabled = obj.optBoolean("ttsEnabled", true),
                    ttsText = obj.optString("ttsText", ""),
                    ttsVolume = obj.optInt("ttsVolume", 80),
                    ttsRepeat = obj.optInt("ttsRepeat", 1),
                    quietStart = obj.optString("quietStart", ""),
                    quietEnd = obj.optString("quietEnd", ""),
                    oneShot = obj.optBoolean("oneShot", false)
                )
                AlarmScheduler.saveAndSchedule(this@MainActivity, spec)
            } catch (_: Exception) {
            }
        }

        @JavascriptInterface
        fun cancelAlarm(id: Int) {
            AlarmScheduler.cancel(this@MainActivity, id)
        }

        @JavascriptInterface
        fun speakTts(text: String, volumePct: Int, repeatCount: Int) {
            runOnUiThread {
                val engine = ttsEngine
                if (!ttsReady || engine == null) {
                    Toast.makeText(this@MainActivity, "TTS 음성 엔진을 준비 중입니다.", Toast.LENGTH_SHORT).show()
                    return@runOnUiThread
                }
                val vol = (volumePct.coerceIn(0, 100) / 100f).coerceIn(0.05f, 1.0f)
                val params = Bundle().apply {
                    putFloat(TextToSpeech.Engine.KEY_PARAM_VOLUME, vol)
                }
                val reps = repeatCount.coerceIn(1, 2)
                engine.speak(text, TextToSpeech.QUEUE_FLUSH, params, "preview_1")
                if (reps >= 2) {
                    engine.speak(text, TextToSpeech.QUEUE_ADD, params, "preview_2")
                }
            }
        }

        @JavascriptInterface
        fun stopTts() {
            runOnUiThread {
                try {
                    ttsEngine?.stop()
                } catch (_: Exception) {
                }
            }
        }

        @JavascriptInterface
        fun saveLocalPhoto(fileName: String, base64Data: String): String {
            return try {
                val dir = File(filesDir, "task_photos").apply { mkdirs() }
                val safeName = fileName.replace(Regex("[^a-zA-Z0-9가-힣._-]"), "_").ifBlank {
                    "photo_${System.currentTimeMillis()}.jpg"
                }
                val cleanBase64 = if (base64Data.contains(",")) {
                    base64Data.substringAfter(",")
                } else {
                    base64Data
                }
                val bytes = Base64.decode(cleanBase64, Base64.DEFAULT)
                val outFile = File(dir, safeName)
                outFile.writeBytes(bytes)
                Uri.fromFile(outFile).toString()
            } catch (_: Exception) {
                ""
            }
        }

        @JavascriptInterface
        fun readLocalPhotoBase64(localUri: String): String {
            return try {
                val path = Uri.parse(localUri).path ?: return ""
                val file = File(path)
                val rootPath = File(filesDir, "task_photos").canonicalPath
                if (!file.exists() || !file.canonicalPath.startsWith(rootPath)) return ""
                "data:image/jpeg;base64," + Base64.encodeToString(file.readBytes(), Base64.NO_WRAP)
            } catch (_: Exception) {
                ""
            }
        }

        @JavascriptInterface
        fun getLocalPhotoStats(daysThreshold: Int): String {
            return try {
                val dir = File(filesDir, "task_photos")
                if (!dir.exists() || !dir.isDirectory) {
                    return JSONObject().put("count", 0).put("totalBytes", 0L).put("olderCount", 0).toString()
                }
                val cutoff = System.currentTimeMillis() - (daysThreshold.coerceAtLeast(1).toLong() * 86_400_000L)
                var count = 0
                var totalBytes = 0L
                var olderCount = 0
                dir.listFiles()?.forEach { file ->
                    if (file.isFile) {
                        count++
                        totalBytes += file.length()
                        if (file.lastModified() < cutoff) olderCount++
                    }
                }
                JSONObject().put("count", count).put("totalBytes", totalBytes).put("olderCount", olderCount).toString()
            } catch (_: Exception) {
                "{\"count\":0,\"totalBytes\":0,\"olderCount\":0}"
            }
        }

        @JavascriptInterface
        fun cleanupOldLocalPhotos(daysThreshold: Int, protectedUrisJson: String): String {
            return try {
                val dir = File(filesDir, "task_photos")
                if (!dir.exists() || !dir.isDirectory) {
                    return JSONObject().put("deletedCount", 0).put("freedBytes", 0L).put("remainingCount", 0).put("remainingBytes", 0L).put("deletedUris", JSONArray()).toString()
                }
                val rootPath = dir.canonicalPath
                val protectedPaths = HashSet<String>()
                try {
                    val arr = JSONArray(protectedUrisJson)
                    for (i in 0 until arr.length()) {
                        val rawUri = arr.optString(i, "")
                        val path = Uri.parse(rawUri).path
                        if (!path.isNullOrBlank()) protectedPaths.add(File(path).canonicalPath)
                    }
                } catch (_: Exception) {}
                val cutoff = System.currentTimeMillis() - (daysThreshold.coerceAtLeast(1).toLong() * 86_400_000L)
                var deletedCount = 0
                var freedBytes = 0L
                var remainingCount = 0
                var remainingBytes = 0L
                val deletedUris = JSONArray()
                dir.listFiles()?.forEach { file ->
                    if (file.isFile) {
                        val cPath = file.canonicalPath
                        val isProtected = protectedPaths.contains(cPath)
                        if (cPath.startsWith(rootPath) && !isProtected && file.lastModified() < cutoff) {
                            val size = file.length()
                            val uriStr = Uri.fromFile(file).toString()
                            if (file.delete()) {
                                deletedCount++
                                freedBytes += size
                                deletedUris.put(uriStr)
                            } else {
                                remainingCount++
                                remainingBytes += size
                            }
                        } else {
                            remainingCount++
                            remainingBytes += file.length()
                        }
                    }
                }
                JSONObject().put("deletedCount", deletedCount).put("freedBytes", freedBytes).put("remainingCount", remainingCount).put("remainingBytes", remainingBytes).put("deletedUris", deletedUris).toString()
            } catch (_: Exception) {
                "{\"deletedCount\":0,\"freedBytes\":0,\"remainingCount\":0,\"remainingBytes\":0,\"deletedUris\":[]}"
            }
        }

        @JavascriptInterface
        fun saveCsvFile(fileName: String, csvContent: String): String {
            return try {
                val safeName = fileName.replace(Regex("[^a-zA-Z0-9가-힣._-]"), "_").ifBlank { "cvs_records_${System.currentTimeMillis()}.csv" }
                val bytes = ("\uFEFF" + csvContent).toByteArray(Charsets.UTF_8)
                val internalDir = File(filesDir, "exports").apply { mkdirs() }
                File(internalDir, safeName).writeBytes(bytes)
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    val values = ContentValues().apply {
                        put(MediaStore.Downloads.DISPLAY_NAME, safeName)
                        put(MediaStore.Downloads.MIME_TYPE, "text/csv")
                        put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
                    }
                    val uri = contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)
                    if (uri != null) { contentResolver.openOutputStream(uri)?.use { it.write(bytes) }; return "Downloads/$safeName" }
                }
                val dlDir = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS) ?: internalDir
                val outFile = File(dlDir, safeName); outFile.writeBytes(bytes); outFile.absolutePath
            } catch (_: Exception) { "" }
        }

        @JavascriptInterface
        fun saveBackupJson(fileName: String, jsonContent: String): String {
            return try {
                val safeName = fileName.replace(Regex("[^a-zA-Z0-9가-힣._-]"), "_").ifBlank { "cvs_backup_${System.currentTimeMillis()}.json" }
                val bytes = jsonContent.toByteArray(Charsets.UTF_8)
                val internalDir = File(filesDir, "backups").apply { mkdirs() }
                File(internalDir, safeName).writeBytes(bytes)
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    val values = ContentValues().apply {
                        put(MediaStore.Downloads.DISPLAY_NAME, safeName)
                        put(MediaStore.Downloads.MIME_TYPE, "application/json")
                        put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
                    }
                    val uri = contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)
                    if (uri != null) { contentResolver.openOutputStream(uri)?.use { it.write(bytes) }; return "Downloads/$safeName" }
                }
                val dlDir = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS) ?: internalDir
                val outFile = File(dlDir, safeName); outFile.writeBytes(bytes); outFile.absolutePath
            } catch (_: Exception) { "" }
        }

        @JavascriptInterface
        fun showToast(msg: String) {
            runOnUiThread {
                Toast.makeText(this@MainActivity, msg, Toast.LENGTH_SHORT).show()
            }
        }

        @JavascriptInterface
        fun getAppVersion(): String {
            return try {
                val pInfo = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                    packageManager.getPackageInfo(packageName, PackageManager.PackageInfoFlags.of(0L))
                } else {
                    @Suppress("DEPRECATION")
                    packageManager.getPackageInfo(packageName, 0)
                }
                val code = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                    pInfo.longVersionCode
                } else {
                    @Suppress("DEPRECATION")
                    pInfo.versionCode.toLong()
                }
                "${pInfo.versionName} (Build $code)"
            } catch (_: Exception) {
                "1.6.0 (Build 7)"
            }
        }

        @JavascriptInterface
        fun getInstalledApps(forceRefresh: Boolean): String {
            if (forceRefresh || cachedAppsJson == null) {
                cachedAppsJson = buildInstalledAppsJson()
            }
            return cachedAppsJson ?: "[]"
        }

        @JavascriptInterface
        fun launchApp(targetPackage: String): Boolean {
            return try {
                val launchIntent = packageManager.getLaunchIntentForPackage(targetPackage)
                if (launchIntent != null) {
                    launchIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    startActivity(launchIntent)
                    true
                } else {
                    runOnUiThread {
                        Toast.makeText(this@MainActivity, "실행할 수 없는 앱입니다.", Toast.LENGTH_SHORT).show()
                    }
                    false
                }
            } catch (_: Exception) {
                runOnUiThread {
                    Toast.makeText(this@MainActivity, "앱 실행 중 오류가 발생했습니다.", Toast.LENGTH_SHORT).show()
                }
                false
            }
        }

        @JavascriptInterface
        fun isDefaultLauncher(): Boolean {
            return try {
                val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME)
                val resolveInfo = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                    packageManager.resolveActivity(intent, PackageManager.ResolveInfoFlags.of(PackageManager.MATCH_DEFAULT_ONLY.toLong()))
                } else {
                    @Suppress("DEPRECATION")
                    packageManager.resolveActivity(intent, PackageManager.MATCH_DEFAULT_ONLY)
                }
                resolveInfo?.activityInfo?.packageName == packageName
            } catch (_: Exception) {
                false
            }
        }

        @JavascriptInterface
        fun openHomeLauncherSettings() {
            runOnUiThread {
                try {
                    startActivity(Intent(Settings.ACTION_HOME_SETTINGS))
                } catch (_: Exception) {
                    try {
                        startActivity(Intent(Settings.ACTION_SETTINGS))
                    } catch (_: Exception) {
                        Toast.makeText(this@MainActivity, "홈 설정 화면을 열 수 없습니다.", Toast.LENGTH_SHORT).show()
                    }
                }
            }
        }

        @JavascriptInterface
        fun openSystemSettings() {
            runOnUiThread {
                try {
                    startActivity(Intent(Settings.ACTION_SETTINGS))
                } catch (_: Exception) {
                    Toast.makeText(this@MainActivity, "기기 설정을 열 수 없습니다.", Toast.LENGTH_SHORT).show()
                }
            }
        }

        @JavascriptInterface
        fun getDeviceStatus(): String {
            val batteryIntent = try {
                registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
            } catch (_: Exception) {
                null
            }
            val level = batteryIntent?.getIntExtra(BatteryManager.EXTRA_LEVEL, -1) ?: -1
            val scale = batteryIntent?.getIntExtra(BatteryManager.EXTRA_SCALE, 100) ?: 100
            val status = batteryIntent?.getIntExtra(BatteryManager.EXTRA_STATUS, -1) ?: -1
            val batteryPct = if (level >= 0 && scale > 0) (level * 100) / scale else -1
            val isCharging = status == BatteryManager.BATTERY_STATUS_CHARGING ||
                status == BatteryManager.BATTERY_STATUS_FULL

            val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
            val network = cm.activeNetwork
            val caps = cm.getNetworkCapabilities(network)
            val netType = when {
                caps == null -> "오프라인"
                caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) -> "Wi-Fi"
                caps.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR) -> "모바일"
                caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET) -> "유선"
                else -> "연결됨"
            }

            return JSONObject().apply {
                put("battery", batteryPct)
                put("charging", isCharging)
                put("network", netType)
                put("isDefaultLauncher", isDefaultLauncher())
            }.toString()
        }
    }
}

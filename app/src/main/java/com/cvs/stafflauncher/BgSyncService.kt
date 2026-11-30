package com.cvs.stafflauncher

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL
import java.util.Calendar
import java.util.concurrent.Executors

class BgSyncService : Service() {

    companion object {
        const val PREFS_NAME = "cvs_bg_sync_prefs"
        const val CHANNEL_STATUS = "cvs_bg_sync_status"
        const val CHANNEL_CHAT = "cvs_chat_alert"
        const val CHANNEL_URGENT = "cvs_chat_urgent"
        const val CHANNEL_ATT = "cvs_admin_att_alert"
        const val FOREGROUND_ID = 9101

        fun saveConfig(context: Context, jsonStr: String) {
            try {
                val obj = JSONObject(jsonStr)
                val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
                val ed = prefs.edit()
                if (obj.has("gasUrl")) ed.putString("gasUrl", obj.optString("gasUrl", "").trim())
                if (obj.has("enabled")) ed.putBoolean("enabled", obj.optBoolean("enabled", true))
                if (obj.has("intervalMin")) ed.putInt("intervalMin", obj.optInt("intervalMin", 3))
                if (obj.has("dndEnabled")) ed.putBoolean("dndEnabled", obj.optBoolean("dndEnabled", false))
                if (obj.has("dndStart")) ed.putString("dndStart", obj.optString("dndStart", "23:00"))
                if (obj.has("dndEnd")) ed.putString("dndEnd", obj.optString("dndEnd", "07:00"))
                if (obj.has("dndAllowUrgent")) ed.putBoolean("dndAllowUrgent", obj.optBoolean("dndAllowUrgent", true))
                if (obj.has("adminAttAlert")) ed.putBoolean("adminAttAlert", obj.optBoolean("adminAttAlert", true))
                if (obj.has("userId")) ed.putString("userId", obj.optString("userId", ""))
                if (obj.has("userName")) ed.putString("userName", obj.optString("userName", ""))
                if (obj.has("userRole")) ed.putString("userRole", obj.optString("userRole", "staff"))
                if (obj.has("lastChatTs")) {
                    val incomingTs = obj.optLong("lastChatTs", 0L)
                    val prevTs = prefs.getLong("lastChatTs", 0L)
                    if (incomingTs > prevTs) ed.putLong("lastChatTs", incomingTs)
                }
                ed.apply()
            } catch (_: Exception) {}
        }

        fun getStatusJson(context: Context): String {
            val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            return JSONObject().apply {
                put("enabled", prefs.getBoolean("enabled", true))
                put("intervalMin", prefs.getInt("intervalMin", 3))
                put("hasUrl", prefs.getString("gasUrl", "").orEmpty().isNotBlank())
                put("lastCheckMs", prefs.getLong("lastCheckMs", 0L))
            }.toString()
        }

        fun syncServiceState(context: Context) {
            val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            val enabled = prefs.getBoolean("enabled", true)
            val intervalMin = prefs.getInt("intervalMin", 3)
            val gasUrl = prefs.getString("gasUrl", "").orEmpty().trim()
            val intent = Intent(context, BgSyncService::class.java)
            if (enabled && intervalMin > 0 && gasUrl.startsWith("http")) {
                try { ContextCompat.startForegroundService(context, intent) } catch (_: Exception) {}
            } else {
                try { context.stopService(intent) } catch (_: Exception) {}
            }
        }
    }

    private val handler = Handler(Looper.getMainLooper())
    private val executor = Executors.newSingleThreadExecutor()

    private val pollRunnable = object : Runnable {
        override fun run() {
            val prefs = getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            val enabled = prefs.getBoolean("enabled", true)
            val intervalMin = prefs.getInt("intervalMin", 3)
            val gasUrl = prefs.getString("gasUrl", "").orEmpty().trim()
            if (!enabled || intervalMin <= 0 || !gasUrl.startsWith("http")) {
                stopSelf()
                return
            }
            executor.execute { performBgCheck(gasUrl) }
            handler.postDelayed(this, intervalMin.coerceIn(1, 60) * 60_000L)
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null
    override fun onCreate() { super.onCreate(); ensureChannels() }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val prefs = getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        val enabled = prefs.getBoolean("enabled", true)
        val intervalMin = prefs.getInt("intervalMin", 3)
        val gasUrl = prefs.getString("gasUrl", "").orEmpty().trim()
        if (!enabled || intervalMin <= 0 || !gasUrl.startsWith("http")) { stopSelf(); return START_NOT_STICKY }
        val notif = buildOngoingNotification(intervalMin)
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                startForeground(FOREGROUND_ID, notif, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
            } else {
                startForeground(FOREGROUND_ID, notif)
            }
        } catch (_: Exception) { stopSelf(); return START_NOT_STICKY }
        handler.removeCallbacks(pollRunnable)
        handler.postDelayed(pollRunnable, 12_000L)
        return START_STICKY
    }

    override fun onDestroy() {
        handler.removeCallbacks(pollRunnable)
        try { executor.shutdownNow() } catch (_: Exception) {}
        super.onDestroy()
    }

    private fun ensureChannels() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        nm.createNotificationChannel(NotificationChannel(CHANNEL_STATUS, "백그라운드 동기화 대기", NotificationManager.IMPORTANCE_MIN).apply { setShowBadge(false) })
        nm.createNotificationChannel(NotificationChannel(CHANNEL_CHAT, "매장 톡방 새 메시지", NotificationManager.IMPORTANCE_HIGH).apply { enableVibration(true) })
        nm.createNotificationChannel(NotificationChannel(CHANNEL_URGENT, "매장 톡방 긴급 알림", NotificationManager.IMPORTANCE_HIGH).apply {
            enableVibration(true)
            vibrationPattern = longArrayOf(0, 350, 150, 350, 150, 500)
        })
        nm.createNotificationChannel(NotificationChannel(CHANNEL_ATT, "관리자 출퇴근 알림", NotificationManager.IMPORTANCE_HIGH).apply { enableVibration(true) })
    }

    private fun buildOngoingNotification(intervalMin: Int): Notification {
        val openIntent = Intent(this, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP
            putExtra("open_screen", "chat")
        }
        val pi = PendingIntent.getActivity(this, 9101, openIntent, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        return NotificationCompat.Builder(this, CHANNEL_STATUS)
            .setSmallIcon(android.R.drawable.ic_dialog_email)
            .setContentTitle("매장 톡방 · 알림 대기 중")
            .setContentText("${intervalMin}분마다 새 메시지 및 출퇴근을 확인합니다.")
            .setOngoing(true)
            .setSilent(true)
            .setContentIntent(pi)
            .build()
    }

    private fun isInDndWindow(enabled: Boolean, startStr: String, endStr: String): Boolean {
        if (!enabled) return false
        return try {
            val sp = startStr.split(":")
            val ep = endStr.split(":")
            if (sp.size < 2 || ep.size < 2) return false
            val sMin = sp[0].toInt() * 60 + sp[1].toInt()
            val eMin = ep[0].toInt() * 60 + ep[1].toInt()
            val cal = Calendar.getInstance()
            val nMin = cal.get(Calendar.HOUR_OF_DAY) * 60 + cal.get(Calendar.MINUTE)
            if (sMin <= eMin) nMin in sMin until eMin else (nMin >= sMin || nMin < eMin)
        } catch (_: Exception) { false }
    }

    private fun performBgCheck(gasUrl: String) {
        try {
            val sep = if (gasUrl.contains("?")) "&" else "?"
            val raw = fetchUrl(gasUrl + sep + "action=bgCheck") ?: return
            val json = JSONObject(raw)
            if (json.optString("status") != "ok") return
            val prefs = getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            prefs.edit().putLong("lastCheckMs", System.currentTimeMillis()).apply()

            val inDnd = isInDndWindow(prefs.getBoolean("dndEnabled", false), prefs.getString("dndStart", "23:00").orEmpty(), prefs.getString("dndEnd", "07:00").orEmpty())
            val dndAllowUrgent = prefs.getBoolean("dndAllowUrgent", true)
            val myId = prefs.getString("userId", "").orEmpty()
            val myName = prefs.getString("userName", "").orEmpty()
            val myRole = prefs.getString("userRole", "staff").orEmpty()
            val adminAttAlert = prefs.getBoolean("adminAttAlert", true)

            val chats = json.optJSONArray("latestChats") ?: json.optJSONArray("Chat_Messages")
            if (chats != null) handleChats(prefs, chats, myId, myName, inDnd, dndAllowUrgent)

            val atts = json.optJSONArray("latestAttendance") ?: json.optJSONArray("Attendance")
            if (atts != null && myRole == "admin" && adminAttAlert) handleAttendance(prefs, atts, inDnd)
        } catch (_: Exception) {}
    }

    private fun handleChats(prefs: android.content.SharedPreferences, chats: JSONArray, myId: String, myName: String, inDnd: Boolean, dndAllowUrgent: Boolean) {
        val lastTs = prefs.getLong("lastChatTs", 0L)
        var maxTs = lastTs
        val normal = mutableListOf<JSONObject>()
        val urgent = mutableListOf<JSONObject>()
        for (i in 0 until chats.length()) {
            val m = chats.optJSONObject(i) ?: continue
            val ts = m.optLong("timestampMs", 0L)
            if (ts > maxTs) maxTs = ts
            if (lastTs == 0L || ts <= lastTs) continue
            val sId = m.optString("senderId", "")
            val sName = m.optString("senderName", "")
            if ((myId.isNotBlank() && sId == myId) || (myName.isNotBlank() && sName == myName)) continue
            val u = m.opt("urgent")
            if (u == true || u?.toString()?.equals("true", true) == true) urgent.add(m) else normal.add(m)
        }
        if (maxTs > lastTs) prefs.edit().putLong("lastChatTs", maxTs).apply()
        else if (lastTs == 0L) prefs.edit().putLong("lastChatTs", System.currentTimeMillis()).apply()

        if (urgent.isNotEmpty() && (!inDnd || dndAllowUrgent)) {
            val last = urgent.last()
            val sender = last.optString("senderName", "근무자")
            val text = last.optString("text", "").ifBlank { if (last.optString("photoUrl", "").isNotBlank()) "📷 긴급 사진" else "긴급 메시지" }
            fireNotif(CHANNEL_URGENT, 9201, if (urgent.size > 1) "🚨 [긴급] $sender 외 ${urgent.size - 1}건" else "🚨 [긴급] $sender", text, "chat")
        } else if (normal.isNotEmpty() && !inDnd) {
            val last = normal.last()
            val sender = last.optString("senderName", "근무자")
            val text = last.optString("text", "").ifBlank { if (last.optString("photoUrl", "").isNotBlank()) "📷 사진 전송" else "새 메시지" }
            fireNotif(CHANNEL_CHAT, 9202, if (normal.size > 1) "💬 매장 톡방 (${normal.size}건)" else "💬 $sender", text, "chat")
        }
    }

    private fun handleAttendance(prefs: android.content.SharedPreferences, atts: JSONArray, inDnd: Boolean) {
        val prevRaw = prefs.getString("attStateMap", "").orEmpty()
        val prevMap = try { if (prevRaw.isNotBlank()) JSONObject(prevRaw) else null } catch (_: Exception) { null }
        val nextMap = JSONObject()
        val events = mutableListOf<Pair<String, String>>()
        for (i in 0 until atts.length()) {
            val a = atts.optJSONObject(i) ?: continue
            val id = a.optString("id", "")
            if (id.isBlank()) continue
            val cIn = a.optString("clockIn", "")
            val cOut = a.optString("clockOut", "")
            val st = if (cOut.isNotBlank()) "out" else "in"
            nextMap.put(id, st)
            if (prevMap != null) {
                val w = a.optString("workerName", "근무자")
                val t = a.optString("type", "")
                val d = a.optString("date", "")
                if (!prevMap.has(id)) {
                    events.add(if (st == "in") "🟢 출근 알림: $w" to "$d $cIn 출근 ($t)" else "🔴 출퇴근: $w" to "$d $cIn~$cOut ($t)")
                } else if (prevMap.optString(id) == "in" && st == "out") {
                    events.add("🔴 퇴근 알림: $w" to "$d $cOut 퇴근 완료 ($t)")
                }
            }
        }
        prefs.edit().putString("attStateMap", nextMap.toString()).apply()
        if (prevMap != null && events.isNotEmpty() && !inDnd) {
            val latest = events.last()
            fireNotif(CHANNEL_ATT, 9203, latest.first, if (events.size > 1) "${latest.second} 외 ${events.size - 1}건" else latest.second, "records")
        }
    }

    private fun fireNotif(chId: String, nId: Int, title: String, body: String, openScreen: String) {
        val intent = Intent(this, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP
            putExtra("open_screen", openScreen)
        }
        val pi = PendingIntent.getActivity(this, nId, intent, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val notif = NotificationCompat.Builder(this, chId)
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .setContentTitle(title)
            .setContentText(body)
            .setStyle(NotificationCompat.BigTextStyle().bigText(body))
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setAutoCancel(true)
            .setContentIntent(pi)
            .build()
        (getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).notify(nId, notif)
    }

    private fun fetchUrl(urlStr: String, depth: Int = 0): String? {
        if (depth > 5) return null
        var conn: HttpURLConnection? = null
        return try {
            conn = (URL(urlStr).openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                instanceFollowRedirects = true
                connectTimeout = 15_000
                readTimeout = 15_000
            }
            val code = conn.responseCode
            if (code in 300..399) {
                val loc = conn.getHeaderField("Location")
                if (!loc.isNullOrBlank()) { conn.disconnect(); return fetchUrl(loc, depth + 1) }
            }
            if (code !in 200..299) return null
            BufferedReader(InputStreamReader(conn.inputStream, Charsets.UTF_8)).use { it.readText() }
        } catch (_: Exception) { null } finally { conn?.disconnect() }
    }
}

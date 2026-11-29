package com.cvs.stafflauncher

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.media.AudioAttributes
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.PowerManager
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import androidx.core.app.NotificationCompat
import java.util.Calendar
import java.util.Locale
import java.util.concurrent.atomic.AtomicBoolean

class AlarmReceiver : BroadcastReceiver() {

    override fun onReceive(context: Context, intent: Intent) {
        val title = intent.getStringExtra("title") ?: "편의점 업무 알림"
        val message = intent.getStringExtra("message") ?: "예정된 업무를 확인해 주세요."
        val notifId = intent.getIntExtra("id", 1001)
        val hour = intent.getIntExtra("hour", -1)
        val minute = intent.getIntExtra("minute", -1)
        val ttsEnabled = intent.getBooleanExtra("ttsEnabled", true)
        val ttsText = intent.getStringExtra("ttsText").orEmpty().ifBlank { "$title. $message" }
        val ttsVolume = intent.getIntExtra("ttsVolume", 80).coerceIn(0, 100)
        val ttsRepeat = intent.getIntExtra("ttsRepeat", 1).coerceIn(1, 2)
        val quietStart = intent.getStringExtra("quietStart").orEmpty()
        val quietEnd = intent.getStringExtra("quietEnd").orEmpty()
        val oneShot = intent.getBooleanExtra("oneShot", false)

        val channelId = "cvs_shift_tasks"
        val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                channelId,
                "편의점 업무 알림",
                NotificationManager.IMPORTANCE_HIGH
            ).apply {
                description = "시간대별 필수 업무 및 수동 알람"
                enableVibration(true)
            }
            manager.createNotificationChannel(channel)
        }

        val openIntent = Intent(context, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
        }
        val pendingIntent = PendingIntent.getActivity(
            context,
            notifId,
            openIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        val notification = NotificationCompat.Builder(context, channelId)
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentTitle(title)
            .setContentText(message)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setAutoCancel(true)
            .setContentIntent(pendingIntent)
            .build()

        manager.notify(notifId, notification)

        // 일회성 수동 알람이면 저장 목록에서 정리하고, 일일 반복 알람이면 다음 날 재예약
        if (oneShot) {
            AlarmScheduler.removeSavedOnly(context, notifId)
        } else if (hour in 0..23 && minute in 0..59) {
            AlarmScheduler.scheduleInternal(
                context = context,
                spec = AlarmScheduler.AlarmSpec(
                    id = notifId,
                    hour = hour,
                    minute = minute,
                    title = title,
                    message = message,
                    ttsEnabled = ttsEnabled,
                    ttsText = ttsText,
                    ttsVolume = ttsVolume,
                    ttsRepeat = ttsRepeat,
                    quietStart = quietStart,
                    quietEnd = quietEnd,
                    oneShot = false
                ),
                forceTomorrow = true
            )
        }

        val inQuietHours = isNowInQuietWindow(quietStart, quietEnd)
        if (!ttsEnabled || ttsVolume <= 0 || inQuietHours) {
            return
        }

        // 백그라운드/화면 꺼짐 상태에서도 TTS 문장을 끝까지 읽도록 goAsync + WakeLock 사용
        val pendingResult = goAsync()
        val appCtx = context.applicationContext
        val pm = appCtx.getSystemService(Context.POWER_SERVICE) as PowerManager
        val wakeLock = pm.newWakeLock(
            PowerManager.PARTIAL_WAKE_LOCK,
            "CvsStaffLauncher:AlarmTtsWakeLock"
        ).apply {
            setReferenceCounted(false)
            acquire(9000L)
        }

        val finished = AtomicBoolean(false)
        var ttsRef: TextToSpeech? = null

        fun cleanup() {
            if (finished.compareAndSet(false, true)) {
                try {
                    ttsRef?.stop()
                    ttsRef?.shutdown()
                } catch (_: Exception) {
                }
                try {
                    if (wakeLock.isHeld) wakeLock.release()
                } catch (_: Exception) {
                }
                try {
                    pendingResult.finish()
                } catch (_: Exception) {
                }
            }
        }

        val mainHandler = Handler(Looper.getMainLooper())
        mainHandler.postDelayed({ cleanup() }, 8500L)

        ttsRef = TextToSpeech(appCtx) { status ->
            val engine = ttsRef
            if (status != TextToSpeech.SUCCESS || engine == null) {
                cleanup()
                return@TextToSpeech
            }
            try {
                engine.language = Locale.KOREAN
                engine.setSpeechRate(0.96f)
                engine.setAudioAttributes(
                    AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_ALARM)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                        .build()
                )
                engine.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                    override fun onStart(utteranceId: String?) {}
                    override fun onDone(utteranceId: String?) {
                        if (utteranceId == "utt_final") {
                            mainHandler.post { cleanup() }
                        }
                    }

                    @Deprecated("Deprecated in Java")
                    override fun onError(utteranceId: String?) {
                        mainHandler.post { cleanup() }
                    }

                    override fun onError(utteranceId: String?, errorCode: Int) {
                        mainHandler.post { cleanup() }
                    }
                })

                val volFloat = (ttsVolume / 100f).coerceIn(0.1f, 1.0f)
                val params = Bundle().apply {
                    putFloat(TextToSpeech.Engine.KEY_PARAM_VOLUME, volFloat)
                }

                if (ttsRepeat >= 2) {
                    engine.speak(ttsText, TextToSpeech.QUEUE_FLUSH, params, "utt_first")
                    engine.speak(ttsText, TextToSpeech.QUEUE_ADD, params, "utt_final")
                } else {
                    engine.speak(ttsText, TextToSpeech.QUEUE_FLUSH, params, "utt_final")
                }
            } catch (_: Exception) {
                cleanup()
            }
        }
    }

    private fun isNowInQuietWindow(startHm: String, endHm: String): Boolean {
        if (startHm.isBlank() || endHm.isBlank()) return false
        val sParts = startHm.split(":")
        val eParts = endHm.split(":")
        if (sParts.size < 2 || eParts.size < 2) return false
        val sh = sParts[0].toIntOrNull() ?: return false
        val sm = sParts[1].toIntOrNull() ?: return false
        val eh = eParts[0].toIntOrNull() ?: return false
        val em = eParts[1].toIntOrNull() ?: return false

        val startMin = sh * 60 + sm
        val endMin = eh * 60 + em
        if (startMin == endMin) return false

        val cal = Calendar.getInstance()
        val nowMin = cal.get(Calendar.HOUR_OF_DAY) * 60 + cal.get(Calendar.MINUTE)
        return if (startMin < endMin) {
            nowMin in startMin until endMin
        } else {
            nowMin >= startMin || nowMin < endMin
        }
    }
}

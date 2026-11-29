package com.cvs.stafflauncher

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.core.app.NotificationCompat

class AlarmReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val title = intent.getStringExtra("title") ?: "편의점 업무 알림"
        val message = intent.getStringExtra("message") ?: "예정된 업무를 확인해 주세요."
        val notifId = intent.getIntExtra("id", 1001)
        val hour = intent.getIntExtra("hour", -1)
        val minute = intent.getIntExtra("minute", -1)

        val channelId = "cvs_shift_tasks"
        val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                channelId,
                "편의점 업무 알림",
                NotificationManager.IMPORTANCE_HIGH
            ).apply {
                description = "시간대별 필수 업무(폐기, 물류, 청소 등) 알림"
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

        // 다음 날 동일 시각 알림 자동 재예약
        if (hour in 0..23 && minute in 0..59) {
            AlarmScheduler.scheduleDaily(
                context = context,
                id = notifId,
                hour = hour,
                minute = minute,
                title = title,
                message = message,
                forceTomorrow = true
            )
        }
    }
}

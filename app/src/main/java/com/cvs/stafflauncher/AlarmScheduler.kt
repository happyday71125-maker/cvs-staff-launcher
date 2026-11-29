package com.cvs.stafflauncher

import android.app.AlarmManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.os.Build
import org.json.JSONArray
import org.json.JSONObject
import java.util.Calendar

object AlarmScheduler {
    private const val PREF_NAME = "cvs_launcher_alarms"
    private const val KEY_ALARMS = "saved_alarms"

    fun saveAndSchedule(
        context: Context,
        id: Int,
        hour: Int,
        minute: Int,
        title: String,
        message: String
    ) {
        val list = loadSavedAlarms(context)
        val updated = JSONArray()
        for (i in 0 until list.length()) {
            val item = list.optJSONObject(i) ?: continue
            if (item.optInt("id") != id) {
                updated.put(item)
            }
        }
        updated.put(JSONObject().apply {
            put("id", id)
            put("hour", hour)
            put("minute", minute)
            put("title", title)
            put("message", message)
        })
        saveAlarms(context, updated)
        scheduleDaily(context, id, hour, minute, title, message)
    }

    fun scheduleDaily(
        context: Context,
        id: Int,
        hour: Int,
        minute: Int,
        title: String,
        message: String,
        forceTomorrow: Boolean = false
    ) {
        val alarmManager = context.getSystemService(Context.ALARM_SERVICE) as AlarmManager
        val intent = Intent(context, AlarmReceiver::class.java).apply {
            putExtra("id", id)
            putExtra("hour", hour)
            putExtra("minute", minute)
            putExtra("title", title)
            putExtra("message", message)
        }
        val pendingIntent = PendingIntent.getBroadcast(
            context,
            id,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        val cal = Calendar.getInstance().apply {
            set(Calendar.HOUR_OF_DAY, hour)
            set(Calendar.MINUTE, minute)
            set(Calendar.SECOND, 0)
            set(Calendar.MILLISECOND, 0)
            if (forceTomorrow || timeInMillis <= System.currentTimeMillis()) {
                add(Calendar.DAY_OF_YEAR, 1)
            }
        }

        try {
            val canExact = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                alarmManager.canScheduleExactAlarms()
            } else {
                true
            }
            if (canExact) {
                alarmManager.setExactAndAllowWhileIdle(
                    AlarmManager.RTC_WAKEUP,
                    cal.timeInMillis,
                    pendingIntent
                )
            } else {
                alarmManager.setAndAllowWhileIdle(
                    AlarmManager.RTC_WAKEUP,
                    cal.timeInMillis,
                    pendingIntent
                )
            }
        } catch (_: SecurityException) {
            alarmManager.setAndAllowWhileIdle(
                AlarmManager.RTC_WAKEUP,
                cal.timeInMillis,
                pendingIntent
            )
        }
    }

    fun cancel(context: Context, id: Int) {
        val alarmManager = context.getSystemService(Context.ALARM_SERVICE) as AlarmManager
        val intent = Intent(context, AlarmReceiver::class.java)
        val pendingIntent = PendingIntent.getBroadcast(
            context,
            id,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        alarmManager.cancel(pendingIntent)

        val list = loadSavedAlarms(context)
        val updated = JSONArray()
        for (i in 0 until list.length()) {
            val item = list.optJSONObject(i) ?: continue
            if (item.optInt("id") != id) {
                updated.put(item)
            }
        }
        saveAlarms(context, updated)
    }

    fun rescheduleAll(context: Context) {
        val list = loadSavedAlarms(context)
        for (i in 0 until list.length()) {
            val item = list.optJSONObject(i) ?: continue
            val id = item.optInt("id", -1)
            val hour = item.optInt("hour", -1)
            val minute = item.optInt("minute", -1)
            val title = item.optString("title", "편의점 업무 알림")
            val message = item.optString("message", "예정된 업무를 확인해 주세요.")
            if (id >= 0 && hour in 0..23 && minute in 0..59) {
                scheduleDaily(context, id, hour, minute, title, message)
            }
        }
    }

    private fun loadSavedAlarms(context: Context): JSONArray {
        val pref = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
        val raw = pref.getString(KEY_ALARMS, "[]") ?: "[]"
        return try {
            JSONArray(raw)
        } catch (_: Exception) {
            JSONArray()
        }
    }

    private fun saveAlarms(context: Context, array: JSONArray) {
        val pref = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
        pref.edit().putString(KEY_ALARMS, array.toString()).apply()
    }
}

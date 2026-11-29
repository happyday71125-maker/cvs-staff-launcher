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

    data class AlarmSpec(
        val id: Int,
        val hour: Int,
        val minute: Int,
        val title: String,
        val message: String,
        val ttsEnabled: Boolean = true,
        val ttsText: String = "",
        val ttsVolume: Int = 80,
        val ttsRepeat: Int = 1,
        val quietStart: String = "",
        val quietEnd: String = "",
        val oneShot: Boolean = false
    )

    fun saveAndSchedule(context: Context, spec: AlarmSpec) {
        val list = loadSavedAlarms(context)
        val updated = JSONArray()
        for (i in 0 until list.length()) {
            val item = list.optJSONObject(i) ?: continue
            if (item.optInt("id") != spec.id) {
                updated.put(item)
            }
        }
        updated.put(JSONObject().apply {
            put("id", spec.id)
            put("hour", spec.hour)
            put("minute", spec.minute)
            put("title", spec.title)
            put("message", spec.message)
            put("ttsEnabled", spec.ttsEnabled)
            put("ttsText", spec.ttsText)
            put("ttsVolume", spec.ttsVolume)
            put("ttsRepeat", spec.ttsRepeat)
            put("quietStart", spec.quietStart)
            put("quietEnd", spec.quietEnd)
            put("oneShot", spec.oneShot)
        })
        saveAlarms(context, updated)
        scheduleInternal(context, spec, forceTomorrow = false)
    }

    fun scheduleInternal(
        context: Context,
        spec: AlarmSpec,
        forceTomorrow: Boolean = false
    ) {
        val alarmManager = context.getSystemService(Context.ALARM_SERVICE) as AlarmManager
        val intent = Intent(context, AlarmReceiver::class.java).apply {
            putExtra("id", spec.id)
            putExtra("hour", spec.hour)
            putExtra("minute", spec.minute)
            putExtra("title", spec.title)
            putExtra("message", spec.message)
            putExtra("ttsEnabled", spec.ttsEnabled)
            putExtra("ttsText", spec.ttsText)
            putExtra("ttsVolume", spec.ttsVolume)
            putExtra("ttsRepeat", spec.ttsRepeat)
            putExtra("quietStart", spec.quietStart)
            putExtra("quietEnd", spec.quietEnd)
            putExtra("oneShot", spec.oneShot)
        }
        val pendingIntent = PendingIntent.getBroadcast(
            context,
            spec.id,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        val cal = Calendar.getInstance().apply {
            set(Calendar.HOUR_OF_DAY, spec.hour)
            set(Calendar.MINUTE, spec.minute)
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
        removeSavedOnly(context, id)
    }

    fun removeSavedOnly(context: Context, id: Int) {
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
        val kept = JSONArray()
        for (i in 0 until list.length()) {
            val item = list.optJSONObject(i) ?: continue
            val id = item.optInt("id", -1)
            val hour = item.optInt("hour", -1)
            val minute = item.optInt("minute", -1)
            if (id < 0 || hour !in 0..23 || minute !in 0..59) continue
            val spec = AlarmSpec(
                id = id,
                hour = hour,
                minute = minute,
                title = item.optString("title", "편의점 업무 알림"),
                message = item.optString("message", "예정된 업무를 확인해 주세요."),
                ttsEnabled = item.optBoolean("ttsEnabled", true),
                ttsText = item.optString("ttsText", ""),
                ttsVolume = item.optInt("ttsVolume", 80),
                ttsRepeat = item.optInt("ttsRepeat", 1),
                quietStart = item.optString("quietStart", ""),
                quietEnd = item.optString("quietEnd", ""),
                oneShot = item.optBoolean("oneShot", false)
            )
            scheduleInternal(context, spec, forceTomorrow = false)
            kept.put(item)
        }
        saveAlarms(context, kept)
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

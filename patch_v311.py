import os, sys, re

root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")
sched_p = os.path.join(root, "app", "src", "main", "java", "com", "cvs", "stafflauncher", "AlarmScheduler.kt")
recv_p = os.path.join(root, "app", "src", "main", "java", "com", "cvs", "stafflauncher", "AlarmReceiver.kt")

# 1. Bump versionCode 37 / versionName "3.1.1"
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 37", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.1.1"', g)
open(gp, "w", encoding="utf-8").write(g)

# 2. Patch AlarmScheduler.kt: add isAlarmActive() + expand cancelAll() to 200..350 & 1000..1050
sc = open(sched_p, encoding="utf-8").read()
if "for (i in 200..350)" not in sc:
    sc = sc.replace(
        "for (i in 100..160) ids.add(i)",
        "for (i in 100..160) ids.add(i)\n        for (i in 200..350) ids.add(i)\n        for (i in 1000..1050) ids.add(i)",
        1,
    )
if "fun isAlarmActive(" not in sc:
    helper = """    fun isAlarmActive(context: Context, id: Int): Boolean {
        val list = loadSavedAlarms(context)
        for (i in 0 until list.length()) {
            val item = list.optJSONObject(i) ?: continue
            if (item.optInt("id", -1) == id) return true
        }
        return false
    }

    fun cancel("""
    sc = sc.replace("    fun cancel(", helper, 1)
open(sched_p, "w", encoding="utf-8").write(sc)

# 3. Patch AlarmReceiver.kt: verify notifId is still active before notifying/speaking/rescheduling
rc = open(recv_p, encoding="utf-8").read()
if "AlarmScheduler.isAlarmActive(" not in rc:
    guard = """        val notifId = intent.getIntExtra("id", -1)
        if (notifId < 0 || !AlarmScheduler.isAlarmActive(context, notifId)) {
            if (notifId >= 0) AlarmScheduler.cancel(context, notifId)
            return
        }"""
    rc = rc.replace('        val notifId = intent.getIntExtra("id", 1001)', guard, 1)
open(recv_p, "w", encoding="utf-8").write(rc)

# 4. Patch index.html
h = open(hp, encoding="utf-8").read()

# 4a. Keep staff on Home screen after quickStaffClockIn()
h = re.sub(r'if\s*\(!isAdmin\(\)\)\s*\{\s*go\("checklist"\);\s*\}', '/* v3.1.1: stay on home */', h)

# 4b. Allow empty Tasks / Manual_Alarms arrays from Google Sheets to clear local defaults
h = h.replace(
    "if (Array.isArray(json.Tasks) && json.Tasks.length) {",
    "if (Array.isArray(json.Tasks)) {",
)
h = h.replace(
    "if (Array.isArray(json.Manual_Alarms) && json.Manual_Alarms.length) {",
    "if (Array.isArray(json.Manual_Alarms)) {",
)

# 4c. Force alarm resync inside deleteTask & deleteManualAlarm
h = h.replace(
    'if (window.AndroidBridge && window.AndroidBridge.cancelAlarm) window.AndroidBridge.cancelAlarm(Number(id));\n  saveDB();\n  syncTableToGoogle("Tasks"',
    'if (window.AndroidBridge && window.AndroidBridge.cancelAlarm) window.AndroidBridge.cancelAlarm(Number(id));\n  saveDB();\n  if (typeof _aFp !== "undefined") _aFp = "";\n  if (typeof registerNativeAlarms === "function") registerNativeAlarms();\n  syncTableToGoogle("Tasks"',
)
h = h.replace(
    'if (window.AndroidBridge && window.AndroidBridge.cancelAlarm) window.AndroidBridge.cancelAlarm(Number(id));\n  saveDB();\n  syncTableToGoogle("Manual_Alarms"',
    'if (window.AndroidBridge && window.AndroidBridge.cancelAlarm) window.AndroidBridge.cancelAlarm(Number(id));\n  saveDB();\n  if (typeof _aFp !== "undefined") _aFp = "";\n  if (typeof registerNativeAlarms === "function") registerNativeAlarms();\n  syncTableToGoogle("Manual_Alarms"',
)

# 4d. One-time purge on first launch of v3.1.1
V311_JS = """<script id="v311-script">
(function(){
  try {
    if (localStorage.getItem("SEV_ALARM_PURGE_V311") !== "1") {
      localStorage.setItem("SEV_ALARM_PURGE_V311", "1");
      setTimeout(function(){
        if (window.AndroidBridge && window.AndroidBridge.cancelAllAlarms) window.AndroidBridge.cancelAllAlarms();
        if (typeof _aFp !== "undefined") _aFp = "";
        if (typeof registerNativeAlarms === "function") registerNativeAlarms();
      }, 700);
    }
  } catch(e) {}
})();
</script>"""
if 'id="v311-script"' not in h:
    h = h.replace("</body>", V311_JS + "\n</body>", 1)

open(hp, "w", encoding="utf-8").write(h)
print("v3.1.1 patch applied successfully.")

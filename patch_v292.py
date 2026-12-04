import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:45]))

# 1. Bump versionCode 34 / versionName 2.9.2
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 34',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.9.2"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)

# 2. Add cancelAll(context) to AlarmScheduler.kt (wipes all saved + legacy orphan PendingIntents)
as_p=os.path.join(R,"app/src/main/java/com/cvs/stafflauncher/AlarmScheduler.kt")
as_t=open(as_p,encoding="utf-8").read()
cancel_all_kt='''    fun cancelAll(context: Context) {
        val alarmManager = context.getSystemService(Context.ALARM_SERVICE) as AlarmManager
        val ids = mutableSetOf<Int>()
        val list = loadSavedAlarms(context)
        for (i in 0 until list.length()) {
            val item = list.optJSONObject(i) ?: continue
            ids.add(item.optInt("id"))
        }
        for (i in 1..60) ids.add(i)
        for (i in 100..160) ids.add(i)
        for (i in 70000..70060) ids.add(i)
        for (id in ids) {
            val intent = Intent(context, AlarmReceiver::class.java)
            val pi = PendingIntent.getBroadcast(
                context,
                id,
                intent,
                PendingIntent.FLAG_NO_CREATE or PendingIntent.FLAG_IMMUTABLE
            )
            if (pi != null) {
                alarmManager.cancel(pi)
                pi.cancel()
            }
        }
        saveAlarms(context, JSONArray())
    }

    fun cancel(context: Context, id: Int) {'''
if "fun cancelAll(" not in as_t:
    as_t=rp(as_t,"    fun cancel(context: Context, id: Int) {",cancel_all_kt)
    open(as_p,"w",encoding="utf-8").write(as_t)

# 3. Expose cancelAllAlarms() in MainActivity.kt
ma_p=os.path.join(R,"app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
ma_t=open(ma_p,encoding="utf-8").read()
if "fun cancelAllAlarms()" not in ma_t:
    ma_t=rp(ma_t,"        fun cancelAlarm(id: Int) {\n            AlarmScheduler.cancel(this@MainActivity, id)\n        }","        fun cancelAlarm(id: Int) {\n            AlarmScheduler.cancel(this@MainActivity, id)\n        }\n\n        @JavascriptInterface\n        fun cancelAllAlarms() {\n            AlarmScheduler.cancelAll(this@MainActivity)\n        }")
    open(ma_p,"w",encoding="utf-8").write(ma_t)

# 4. Call cancelAllAlarms() before scheduling active alarms in index.html + force clean sync once on v2.9.2 launch
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'if(_fp===_aFp)return;_aFp=_fp;','if(_fp===_aFp)return;_aFp=_fp;\n  if(window.AndroidBridge&&window.AndroidBridge.cancelAllAlarms)window.AndroidBridge.cancelAllAlarms();')
js292='''<script id="sevModernV292Js">
function resetAndResyncAllAlarms(){
  if (window.AndroidBridge && window.AndroidBridge.cancelAllAlarms) window.AndroidBridge.cancelAllAlarms();
  if (typeof _aFp !== "undefined") _aFp = "";
  if (typeof registerNativeAlarms === "function") registerNativeAlarms();
  if (typeof notify === "function") notify("이전 찌꺼기 알람을 모두 삭제하고 현재 목록으로 재등록했습니다.");
}
(function(){
  try {
    if (localStorage.getItem("SEV_ALARM_PURGE_V292") !== "1") {
      localStorage.setItem("SEV_ALARM_PURGE_V292", "1");
      setTimeout(() => {
        if (window.AndroidBridge && window.AndroidBridge.cancelAllAlarms) window.AndroidBridge.cancelAllAlarms();
        if (typeof _aFp !== "undefined") _aFp = "";
        if (typeof registerNativeAlarms === "function") registerNativeAlarms();
      }, 600);
    }
    const stopBtn = document.querySelector("button[onclick*='stopTtsNow']");
    if (stopBtn && !document.getElementById("purgeAlarmsBtn")) {
      const b = document.createElement("button");
      b.id = "purgeAlarmsBtn"; b.type = "button"; b.className = "btn btn-outline";
      b.style.cssText = "width:100%;margin-top:8px;color:#EE2526;border-color:#FECACA;";
      b.textContent = "찌꺼기 알람 전체 초기화 및 재동기화";
      b.onclick = resetAndResyncAllAlarms;
      stopBtn.parentNode.parentNode.appendChild(b);
    }
  } catch(e) {}
})();
</script>'''
if 'id="sevModernV292Js"' not in s: s=s.replace("</body>",js292+"\n</body>",1)
open(p,"w",encoding="utf-8").write(s)
print("292 alarm purge ok")

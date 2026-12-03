import os,re,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:45]))
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 25',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.2.0"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'<button id="editSuppliesBtn" type="button" class="btn-xs" style="display:none;" onclick="openQuickSuppliesEditor()">✏️ 항목 수정</button>','<div style="display:flex;align-items:center;gap:6px;"><select id="hoRemindMinSel" class="btn-xs" style="display:none;padding:3px 6px;" onchange="setHandoverRemindMin(this.value)" title="홈 인수인계 재팝업 간격"><option value="15">🔔 15분</option><option value="30">🔔 30분</option><option value="60">🔔 60분</option><option value="0">🔕 팝업끔</option></select><button id="editSuppliesBtn" type="button" class="btn-xs" style="display:none;" onclick="openQuickSuppliesEditor()">✏️ 항목 수정</button></div>')
s=rp(s,'if(eb) eb.style.display=isAdmin()?"inline-block":"none";','if(eb) eb.style.display=isAdmin()?"inline-block":"none";\n  const rs=document.getElementById("hoRemindMinSel");\n  if(rs){rs.style.display=isAdmin()?"inline-block":"none";rs.value=String(getHandoverRemindMin());}')
s=rp(s,'    DB.settings.quickSupplies=lines;\n    saveDB();','    DB.settings.quickSupplies=lines;\n    saveDB();\n    syncAppSettingsToGoogle();')
s=rp(s,'if(Date.now()-(window._lastHoRemindAt||0)<30*60*1000) return;','const _rm=getHandoverRemindMin();\n    if(!_rm||Date.now()-(window._lastHoRemindAt||0)<_rm*60*1000) return;')
s=rp(s,'if(t)t.textContent=isReminder?"🔔 30분 정기 인수인계 재확인":','if(t)t.textContent=isReminder?`🔔 ${getHandoverRemindMin()}분 정기 인수인계 재확인`:')
s=rp(s,'await syncTableToGoogle("Recurring_Orders", DB.recurringOrders || []);','await syncTableToGoogle("Recurring_Orders", DB.recurringOrders || []);\n    await syncAppSettingsToGoogle();')
s=rp(s,'if (Array.isArray(json.Recurring_Orders)) DB.recurringOrders = json.Recurring_Orders;','if (Array.isArray(json.Recurring_Orders)) DB.recurringOrders = json.Recurring_Orders;\n    if (Array.isArray(json.App_Settings)) applyAppSettingsRows(json.App_Settings);')
add_js='''
function getHandoverRemindMin(){
  const v = DB.settings && DB.settings.handoverRemindMin !== undefined ? Number(DB.settings.handoverRemindMin) : 30;
  return isNaN(v) ? 30 : v;
}
function setHandoverRemindMin(val){
  if(!isAdmin()) return;
  const m = Number(val);
  DB.settings = DB.settings || {};
  DB.settings.handoverRemindMin = isNaN(m) ? 30 : m;
  saveDB();
  syncAppSettingsToGoogle();
  notify(m > 0 ? `🔔 홈 인수인계 재팝업이 ${m}분 간격으로 저장되었습니다.` : "🔕 홈 인수인계 정기 재팝업이 꺼졌습니다.");
}
function syncAppSettingsToGoogle(){
  const rows = [
    { key: "quickSupplies", value: JSON.stringify(getQuickSupplies()), updatedAt: todayStr() + " " + nowTimeStr() },
    { key: "handoverRemindMin", value: String(getHandoverRemindMin()), updatedAt: todayStr() + " " + nowTimeStr() }
  ];
  return syncTableToGoogle("App_Settings", rows).catch(() => {});
}
function applyAppSettingsRows(rows){
  DB.settings = DB.settings || {};
  rows.forEach(r => {
    if (!r || !r.key) return;
    if (r.key === "quickSupplies") {
      try { const arr = JSON.parse(r.value); if (Array.isArray(arr) && arr.length) DB.settings.quickSupplies = arr; } catch(e) {}
    } else if (r.key === "handoverRemindMin") {
      const m = Number(r.value); if (!isNaN(m)) DB.settings.handoverRemindMin = m;
    }
  });
}
'''
i=s.rfind("</script>")
s=s[:i]+add_js+"\n"+s[i:]
open(p,"w",encoding="utf-8").write(s)
subprocess.check_call([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),"patch_v220_ui.py"),R])
print("220 ok")

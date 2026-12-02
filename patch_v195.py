import os,re,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else "."
D=os.path.dirname(os.path.abspath(__file__))
subprocess.check_call([sys.executable,os.path.join(D,"patch_v195a.py"),R])
subprocess.check_call([sys.executable,os.path.join(D,"patch_v195b.py"),R])
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError(o[:30]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'const dS=document.getElementById("dock-sync"); if(dS)dS.style.display=admin?"none":"flex";','const dS=document.getElementById("dock-sync"); if(dS)dS.style.display="flex";')
s=rp(s,'attBar.style.display = isStaff ? "block" : "none";','attBar.style.display = (isStaff && currentScreen === "home") ? "block" : "none";')
n='window.handleAndroidBack = function() {\n  if (document.getElementById("handoverQuickModal") && document.getElementById("handoverQuickModal").classList.contains("open")) { clos'
n+='eHandoverQuickPopup(); return true; }'
s=rp(s,'window.handleAndroidBack = function() {',n)
s=rp(s,'function selectAdminChatRoom(roomId) {','function selectAdminChatRoom(roomId) {\n  _cSig="";')
n='if (typeof refreshStaffAndAdminHomeWidgets === "function") refreshStaffAndAdminHomeWidgets();\n  if (typeof updateHudHandoverBtn === "function") updateHudHandoverBtn();\n  refre'
n+='shDeviceHud();'
s=rp(s,'if (typeof refreshStaffAndAdminHomeWidgets === "function") refreshStaffAndAdminHomeWidgets();\n  refreshDeviceHud();',n)
n='async function pushSingleRow(sheet,data){if(!DB.gasUrl)return{ok:false};try{const r=await fetch(DB.gasUrl,{method:"POST",headers:{"Content-Type":"text/plain;charset=utf-8"},bo'
n+='dy:JSON.stringify({action:"appendRow",sheet,data})});const j=await r.json();return{ok:Boolean(j&&j.status==="ok")};}catch(e){return{ok:false};}}'
s=rp(s,'async function pushSingleRow(sheet,data){if(!DB.gasUrl)return{ok:false};try{const r=await fetch(DB.gasUrl,{method:"POST",body:JSON.stringify({action:"appendRow",sheet,data})});return{ok:r.ok};}catch(e){return{ok:false};}}',n)
n='DB.tasks.filter(t => t.alarmEnabled !== false && String(t.time || "").trim() && (isAdmin() || !currentUser || t.shift === normShift(currentUser.defaultShift) || t.shift === "공'
n+='통")).map(t => ({ time: t.time, title: (!isAdmin() && t.shift === "공통") ? t.title : `[${t.shift}] ${t.title}` }))'
s=rp(s,'DB.tasks.filter(t => t.alarmEnabled !== false && String(t.time || "").trim()).map(t => ({ time: t.time, title: `[${t.shift}] ${t.title}` }))',n)
n='? DB.tasks.filter(t => t.shift === normShift(currentUser.defaultShift) || t.shift === "공통")'
s=rp(s,'? DB.tasks.filter(t => t.shift === (currentUser.defaultShift || "오픈") || t.shift === "공통")',n)
n='applyUiScaleToView((DB.settings || DEFAULT_DB.settings).uiScalePct || 100);\nupdateClockAndAlarm();\nrefreshAdminVisibility();\nrenderShiftTabs();'
s=rp(s,'updateClockAndAlarm();\nrefreshAdminVisibility();\nrenderShiftTabs();',n)
open(p,"w",encoding="utf-8").write(s)
print("195 main ok")

import os,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1)
sp=lambda t,a,b,n:t[:t.index(a)]+n+t[t.index(b,t.index(a)+len(a))+len(b):]
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=sp(s,'if (dockAt','one";','if (dockAtt) dockAtt.style.display = admin ? "flex" : "none"; const dS=document.getElementById("dock-sync"); if(dS)dS.style.display=admin?"none":"flex";')
s=sp(s,'function renderLoginF','간"];','function renderLoginFilterBar(){const bar=document.getElementById("loginFilterBar");if(!bar)return;const cats=getShiftCategories();')
s=rp(s,'(u.defaultShift || "근무자")','normShift(u.defaultShift)')
n='currentUser = user; if(user.role!=="admin"){user.defaultShift=normShift(user.defaultShift);currentShiftFilter=user.defaultShift;}\n  document.getElementById("loginModal")'
s=sp(s,'currentUser = u','dal")',n)
s=rp(s,'  registerNativeAlarms();\n  go(currentScreen);','  go(currentScreen);')
s=rp(s,'currentUser.role === "admin" ? "관리자" : currentUser.defaultShift','currentUser.role === "admin" ? "관리자" : normShift(currentUser.defaultShift)')
s=sp(s,'`${currentUser.d','무 완료`','`${normShift(currentUser.defaultShift)} 타임 오늘 업무 완료`')
n="let _aFp=''; function registerNativeAlarms(){if(!window.AndroidBridge)return;const _fp=JSON.stringify([DB.settings.ttsMaster,DB.settings.ttsVolume,DB.tasks,DB.manualAlarms,(DB.expi"
n+='ryItems||[]).slice(0,20)]);if(_fp===_aFp)return;_aFp=_fp;'
s=sp(s,'function reg','turn;',n)
n='const tS=String(t.time||"").trim();if(t.alarmEnabled===false||!tS){if(window.AndroidBridge.cancelAlarm)window.AndroidBridge.cancelAlarm(id);return;}const parts=tS.split(":").map(Nu'
n+='mber);'
s=sp(s,'if (t.alar','er);',n)
n='${admin?`<span class="badge" style="background:${t.shift===\'공통\'?\'var(--info)\':\'var(--primary)\'};">${esc(t.shift)} ${esc(t.time||"상시")}</span>`:`<span class="badge" style="backgroun'
n+='d:var(--primary);">⏰ ${esc(t.time||"상시")}</span>`}'
s=sp(s,'<span class="badge" style="background:${t.shift === \'공통\'','pan>',n)
n='function renderShiftTabs(){const w=document.getElementById("shiftTabs");if(!w)return;const cs=getShiftCategories(),ts=isAdmin()?[...cs,"공통","전체"]:cs;if(!ts.includes(currentShiftFil'
n+='ter))currentShiftFilter=(!isAdmin()&&currentUser)?normShift(currentUser.defaultShift):(ts[0]||"오픈");w.innerHTML=ts.map(sh=>`<button class="tab ${currentShiftFilter===sh?\'active\':\'\''
n+='}" onclick="setCheckShift(\'${esc(sh)}\', this)">${esc(sh)}</button>`).join("");}'
s=sp(s,'function renderShi',');\n}',n)
open(p,"w",encoding="utf-8").write(s)
print("194c ok")

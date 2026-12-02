import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
p=os.path.join(R,"app/build.gradle")
g=open(p,encoding="utf-8").read()
g=re.sub(r'versionName\s+"[^"]+"','versionName "1.9.9"',re.sub(r"versionCode\s+\d+","versionCode 22",g))
open(p,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
k=open(p,encoding="utf-8").read().replace('"1.9.8 (Build 21)"','"1.9.9 (Build 22)"')
open(p,"w",encoding="utf-8").write(k)
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:40]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'Web Preview 1.9.8','Web Preview 1.9.9')
n='<div class="card" id="adminChecklistDateBar" style="display:none;padding:10px 12px;border:1.5px solid #93C5FD;background:#EFF6FF;"><div style="display:flex;align-items:center;'
n+='gap:6px;flex-wrap:wrap;"><strong style="font-size:13px;color:#1E3A8A;white-space:nowrap;">📅 날짜별 조회</strong><button type="button" class="btn-xs" onclick="shiftChecklistDate(-1)'
n+='">◀</button><input type="date" id="checkDatePicker" class="input" style="margin:0;flex:1;min-width:130px;padding:6px 8px;font-size:13px;" onchange="onChecklistDateChange(this.'
n+='value)" /><button type="button" class="btn-xs" onclick="shiftChecklistDate(1)">▶</button><button type="button" class="btn-xs primary" onclick="onChecklistDateChange(todayStr()'
n+=')">오늘</button></div></div>\n  <div class="card" style="padding:12px 14px;">'
s=rp(s,'<div class="card" style="padding:12px 14px;">',n)
s=rp(s,'<span>오늘의 업무 진행률 (사진: 로컬 영구저장 + 구글 드라이브/시트 자동연동)</span>','<span id="checklistProgressTitle">오늘의 업무 진행률</span>')
n='let checkViewDate = "";\nfunction getChecklistViewDate(){return (isAdmin()&&checkViewDate)?checkViewDate:todayStr();}\nfunction onChecklistDateChange(v){checkViewDate=(v||"").tr'
n+='im()||todayStr();const el=document.getElementById("checkDatePicker");if(el)el.value=checkViewDate;renderChecklist();}\nfunction shiftChecklistDate(delta){const base=getChecklis'
n+='tViewDate(),p=base.split("-").map(Number),dt=new Date(p[0],(p[1]||1)-1,(p[2]||1)+delta);const s=dt.getFullYear()+"-"+String(dt.getMonth()+1).padStart(2,"0")+"-"+String(dt.getD'
n+='ate()).padStart(2,"0");onChecklistDateChange(s);}\nfunction isTaskRelevant(t,dStr,forAdmin){if(!t)return false;const td=String(t.targetDate||"").trim();if(td&&td!==dStr)return '
n+='false;const tw=String(t.targetWorker||"ALL").trim();if(forAdmin)return true;if(!tw||tw==="ALL")return true;return Boolean(currentUser&&currentUser.name===tw);}\nfunction format'
n+='TaskTargetBadge(t,forAdmin){const tw=String(t.targetWorker||"ALL").trim(),td=String(t.targetDate||"").trim();let b="";if(tw&&tw!=="ALL")b+=`<span class="badge" style="backgrou'
n+='nd:#7C3AED;">👤 ${esc(forAdmin?tw:"내 전용")}</span> `;if(td)b+=`<span class="badge" style="background:#0284C7;">📅 ${esc(td)}</span> `;return b;}\nfunction renderChecklist() {'
s=rp(s,'function renderChecklist() {',n)
open(p,"w",encoding="utf-8").write(s)
print("199a ok")

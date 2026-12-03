import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:40]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'const STAFF_CORE_TILE_ORDER = ["checklist", "shelves", "expiry", "handover", "cash", "rules", "chat", "records"];','const STAFF_CORE_TILE_ORDER = ["shelves", "expiry", "cash", "rules", "records"];')
s=rp(s,'DEFAULT_HOME_TILE_ORDER = ["attendance","checklist","alarms","cash","rules","shelves","records","handover","expiry","chat","sync","admin"];','DEFAULT_HOME_TILE_ORDER = ["attendance","shelves","expiry","cash","rules","records","alarms","sync","admin","checklist","handover"];')
s=rp(s,'if (screenName === "chat") { openChatScreen(); } else { stopChatPolling(); }','if (screenName === "chat") { go("handover"); return; } else { stopChatPolling(); }')
n='let adminHoWeekdayFilter = "전체";\nfunction setAdminHoWeekdayFilter(d){adminHoWeekdayFilter=d||"전체";renderHandover();}\nfunction setHandoverWeekday(id,day){if(!isAdmin())return;c'
n+='onst it=(DB.handover||[]).find(h=>h.id===id);if(!it)return;it.targetWeekday=day||"";saveDB();syncTableToGoogle("Handover",DB.handover).catch(()=>{});updateHomeBadges();renderH'
n+='andover();notify(day?`📅 ${day}요일로 분류되었습니다.`:"요일 분류가 해제되었습니다.");}\nfunction renderHomeHeroCards(){const admin=isAdmin(),today=todayStr(),todayWd=["일","월","화","수","목","금","토"][ne'
n+='w Date().getDay()];const tasks=admin?DB.tasks.filter(t=>isTaskRelevant(t,today,true)):(currentUser?DB.tasks.filter(t=>(t.shift===normShift(currentUser.defaultShift)||t.shift=='
n+='="공통")&&isTaskRelevant(t,today,false)):[]);const rem=tasks.filter(t=>!findTodayTaskLog(today,t)).sort((a,b)=>String(a.time||"99:99").localeCompare(String(b.time||"99:99")));co'
n+='nst tb=document.getElementById("heroTaskBadge"),tl=document.getElementById("heroTaskList");if(tb){tb.textContent=rem.length?`미완료 ${rem.length}`:"완료";tb.className="hero-badge"+'
n+='(rem.length?"":" ok");}if(tl){tl.innerHTML=rem.length?rem.slice(0,2).map(t=>`<div class="hero-item">${t.time?esc(t.time)+" ":""}${esc(t.title)}</div>`).join("")+(rem.length>2?'
n+='`<div style="font-size:11px;color:#15803D;font-weight:800;">외 +${rem.length-2}건 더 있음</div>`:""):\'<div class="hero-item" style="color:#15803D;">✅ 오늘 업무 모두 완료!</div>\';}const hos'
n+='=(DB.handover||[]).filter(h=>!h.confirmedBy&&isHandoverRelevantForCurrentUser(h,true)).sort((a,b)=>((b.targetWeekday===todayWd)?1:0)-((a.targetWeekday===todayWd)?1:0));const h'
n+='b=document.getElementById("heroHoBadge"),hl=document.getElementById("heroHoList");if(hb){hb.textContent=hos.length?`미확인 ${hos.length}`:"확인완료";hb.className="hero-badge"+(hos.le'
n+='ngth?"":" ok");}if(hl){hl.innerHTML=hos.length?hos.slice(0,2).map(h=>`<div class="hero-item">${h.targetWeekday?`[${esc(h.targetWeekday)}] `:""}${esc(h.content)}</div>`).join("'
n+='")+(hos.length>2?`<div style="font-size:11px;color:#B45309;font-weight:800;">외 +${hos.length-2}건 더 있음</div>`:""):\'<div class="hero-item" style="color:#64748B;">미확인 전달사항 없음</di'
n+='v>\';}const kC=document.getElementById("kpiUnreadChat");if(kC)kC.textContent=hos.length+"건";}\nfunction updateHomeBadges() {'
s=rp(s,'function updateHomeBadges() {',n)
open(p,"w",encoding="utf-8").write(s)
print("200b ok")

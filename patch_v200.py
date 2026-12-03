import os,re,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else "."
D=os.path.dirname(os.path.abspath(__file__))
subprocess.check_call([sys.executable,os.path.join(D,"patch_v200a.py"),R])
subprocess.check_call([sys.executable,os.path.join(D,"patch_v200b.py"),R])
subprocess.check_call([sys.executable,os.path.join(D,"patch_v200c.py"),R])
subprocess.check_call([sys.executable,os.path.join(D,"patch_v200d.py"),R])
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:40]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'if (typeof refreshStaffAndAdminHomeWidgets === "function") refreshStaffAndAdminHomeWidgets();','if (typeof refreshStaffAndAdminHomeWidgets === "function") refreshStaffAndAdminHomeWidgets();\n  if (typeof renderHomeHeroCards === "function") renderHomeHeroCards();')
s=rp(s,'if (elC) elC.textContent = unreadChat + "건";','if (elC) elC.textContent = (DB.handover||[]).filter(h=>!h.confirmedBy&&isHandoverRelevantForCurrentUser(h,true)).length + "건";')
s=rp(s,'    targetDate,\n    content: txt,','    targetDate,\n    targetWeekday: (document.getElementById("handoverTargetWeekday")||{}).value || "",\n    content: txt,')
n='populateHandoverFormDefaults();\n  const admin = isAdmin();\n  const wdBar = document.getElementById("adminHandoverWeekdayBar");\n  const baseVisible = (DB.handover || []).filter'
n+='(h => admin || isHandoverRelevantForCurrentUser(h, false) || (currentUser && h.author === currentUser.name));\n  if (wdBar) {\n    wdBar.style.display = admin ? "flex" : "none";'
n+='\n    if (admin) {\n      const days = ["전체","월","화","수","목","금","토","일","미분류"];\n      wdBar.innerHTML = days.map(d => {\n        const cnt = d === "전체" ? baseVisible.length : (d'
n+=' === "미분류" ? baseVisible.filter(h => !h.targetWeekday).length : baseVisible.filter(h => h.targetWeekday === d).length);\n        return `<button type="button" class="wd-chip ${'
n+='adminHoWeekdayFilter===d?\'active\':\'\'}" onclick="setAdminHoWeekdayFilter(\'${d}\')">${d}${cnt?` (${cnt})`:""}</button>`;\n      }).join("");\n    }\n  }\n  const visibleItems = (admi'
n+='n && adminHoWeekdayFilter !== "전체") ? baseVisible.filter(h => adminHoWeekdayFilter === "미분류" ? !h.targetWeekday : h.targetWeekday === adminHoWeekdayFilter) : baseVisible;'
s=rp(s,'populateHandoverFormDefaults();\n  const admin = isAdmin();\n  const visibleItems = (DB.handover || []).filter(h => admin || isHandoverRelevantForCurrentUser(h, false) || (currentUser && h.author === currentUser.name));',n)
n='${formatHandoverTargetBadge(h)}${h.targetWeekday?`<span class="badge" style="background:#0F766E;">📆 ${esc(h.targetWeekday)}요일</span>`:""}'
s=rp(s,'${formatHandoverTargetBadge(h)}',n)
n='${admin ? `<select class="btn-xs" style="padding:3px 4px;" onchange="setHandoverWeekday(\'${esc(h.id)}\', this.value)" title="요일 분류"><option value="">요일</option>${["월","화","수","'
n+='목","금","토","일"].map(d=>`<option value="${d}" ${h.targetWeekday===d?"selected":""}>${d}요일</option>`).join("")}</select>` : ""}\n        ${admin ? `'
s=rp(s,'${admin ? `\n          <button class="btn-xs" onclick="openHandoverEditor',n+'\n          <button class="btn-xs" onclick="openHandoverEditor')
open(p,"w",encoding="utf-8").write(s)
print("200 main ok")

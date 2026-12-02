import os,re,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else "."
D=os.path.dirname(os.path.abspath(__file__))
subprocess.check_call([sys.executable,os.path.join(D,"patch_v199a.py"),R])
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:40]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
n='const admin = isAdmin();\n  const today = getChecklistViewDate();\n  const dBar = document.getElementById("adminChecklistDateBar"); if (dBar) dBar.style.display = admin ? "block'
n+='" : "none";\n  const dInp = document.getElementById("checkDatePicker"); if (dInp && dInp.value !== today) dInp.value = today;\n  const pTitle = document.getElementById("checklis'
n+='tProgressTitle"); if (pTitle) pTitle.textContent = (today === todayStr() ? "오늘의 업무 진행률" : `📅 ${today} 업무 기록 조회`);\n  const relAll = DB.tasks.filter(t => isTaskRelevant(t, today'
n+=', admin));\n  const totalAll = relAll.length;\n  const doneAll = relAll.filter(t => Boolean(findTodayTaskLog(today, t))).length;'
s=rp(s,'const today = todayStr();\n  const totalAll = DB.tasks.length;\n  const doneAll = DB.tasks.filter(t => Boolean(findTodayTaskLog(today, t))).length;',n)
s=rp(s,'const admin = isAdmin();\n  const items = DB.tasks.filter(t => (admin&&currentShiftFilter==="공통")?t.shift==="공통":(currentShiftFilter==="전체"||t.shift===currentShiftFilter||t.shift==="공통"));','const items = relAll.filter(t => (admin&&currentShiftFilter==="공통")?t.shift==="공통":(currentShiftFilter==="전체"||t.shift===currentShiftFilter||t.shift==="공통"));')
s=rp(s,'${t.requirePhoto ? \'<span class="badge badge-warn">사진필수</span>\' : \'\'}','${formatTaskTargetBadge(t, admin)}${t.requirePhoto ? \'<span class="badge badge-warn">사진필수</span>\' : \'\'}')
n='const targetWorkerVal = existing ? (existing.targetWorker || "ALL") : "ALL";\n  const targetDateVal = existing ? (existing.targetDate || "") : "";\n  const workerOpts = \'<option'
n+=' value="ALL">📢 전체 근무자 (공통)</option>\' + (DB.users || []).filter(u => u.active && u.role !== "admin").map(u => `<option value="${esc(u.name)}" ${targetWorkerVal === u.name ? "se'
n+='lected" : ""}>👤 ${esc(u.name)} (${esc(normShift(u.defaultShift))})</option>`).join("");\n  const html = `'
s=rp(s,'const html = `\n    <div class="row">\n      <div>\n        <label>근무 구분</label>',n+'\n    <div class="row">\n      <div>\n        <label>근무 구분</label>')
n='<div class="row"><div><label>대상 근무자 (공통 / 개인별)</label><select id="edTaskTargetWorker">${workerOpts}</select></div><div><label>특정 날짜 (선택 · 비우면 매일)</label><input type="date" id='
n+='"edTaskTargetDate" class="input" value="${esc(targetDateVal)}" /></div></div>\n    <label>업무명</label>'
s=rp(s,'<label>업무명</label>',n)
s=rp(s,'ttsText: document.getElementById("edTaskTtsText").value.trim()','ttsText: document.getElementById("edTaskTtsText").value.trim(), targetWorker: (document.getElementById("edTaskTargetWorker")||{}).value || "ALL", targetDate: (document.getElementById("edTaskTargetDate")||{}).value || ""')
s=rp(s,'? DB.tasks.filter(t => t.shift === normShift(currentUser.defaultShift) || t.shift === "공통")','? DB.tasks.filter(t => (t.shift === normShift(currentUser.defaultShift) || t.shift === "공통") && isTaskRelevant(t, today, false))')
s=rp(s,'const myTasks = (DB.tasks || []).filter(t => t.shift === myShift || t.shift === "공통");','const myTasks = (DB.tasks || []).filter(t => (t.shift === myShift || t.shift === "공통") && isTaskRelevant(t, today, false));')
s=rp(s,'order: Number(t.order || 0),','order: Number(t.order || 0), targetWorker: String(t.targetWorker || "ALL"), targetDate: String(t.targetDate || ""),')
open(p,"w",encoding="utf-8").write(s)
print("199 main ok")

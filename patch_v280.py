import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 31',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.8.0"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:45]))

s=s.replace('body.admin-view-clean button[onclick*="openHandoverEditor"],\n','')
s=s.replace('body.admin-view-clean button[onclick*="deleteHandover"] { display:none!important; }','body.admin-view-clean .__v280_noop { display:none!important; }')

s=rp(s,'function openHandoverEditor(id) {\n  if (!isAdmin()) return;\n  const item = DB.handover.find(h => h.id === id);\n  if (!item) return;','function openHandoverEditor(id) {\n  const item = DB.handover.find(h => h.id === id);\n  if (!item) return;\n  if (!isAdmin() && !(currentUser && item.author === currentUser.name)) return notify("작성자 본인 또는 관리자만 수정할 수 있습니다.");')
s=rp(s,'function deleteHandover(id) {\n  if (!isAdmin()) return;\n  DB.handover = DB.handover.filter(h => h.id !== id);','function deleteHandover(id) {\n  const item = DB.handover.find(h => h.id === id);\n  if (!item) return;\n  if (!isAdmin() && !(currentUser && item.author === currentUser.name)) return notify("작성자 본인 또는 관리자만 삭제할 수 있습니다.");\n  if (!confirm("이 전달사항을 삭제할까요?")) return;\n  DB.handover = DB.handover.filter(h => h.id !== id);')

old_btns = '''${admin ? `
          <button class="btn-xs" onclick="openHandoverEditor('${esc(h.id)}')">✏️</button>
          <button class="btn-xs danger" onclick="deleteHandover('${esc(h.id)}')">🗑️</button>
        ` : ''}'''
new_btns = '''${(admin || (currentUser && h.author === currentUser.name)) ? `
          <button class="btn-xs" onclick="openHandoverEditor('${esc(h.id)}')">수정</button>
          <button class="btn-xs danger" onclick="deleteHandover('${esc(h.id)}')">삭제</button>
        ` : ''}'''
s=rp(s,old_btns,new_btns)

s=rp(s,'function isHandoverRelevantForCurrentUser(h, checkDateNow) {\n  if (!h) return false;','function isStaffHandoverExpired7d(h) {\n  if (!h) return false;\n  if (h.type === "관리자공지" || h.type === "자동발주") return false;\n  const adminNames = (DB.users || []).filter(u => u.role === "admin").map(u => u.name);\n  if (adminNames.includes(h.author)) return false;\n  let dStr = String(h.targetDate || "").trim();\n  if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(dStr)) {\n    const m = String(h.createdAt || "").match(/(\\d{4})[.\\-/]\\s*(\\d{1,2})[.\\-/]\\s*(\\d{1,2})/);\n    if (m) dStr = m[1] + "-" + String(m[2]).padStart(2,"0") + "-" + String(m[3]).padStart(2,"0");\n  }\n  if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(dStr)) return false;\n  const itemTs = new Date(dStr + "T00:00:00").getTime();\n  const todayTs = new Date(todayStr() + "T00:00:00").getTime();\n  if (isNaN(itemTs) || isNaN(todayTs)) return false;\n  return Math.floor((todayTs - itemTs) / 86400000) >= 7;\n}\nfunction isHandoverRelevantForCurrentUser(h, checkDateNow) {\n  if (!h) return false;\n  if (!window._showExpiredStaffHo && isStaffHandoverExpired7d(h)) return false;')

s=rp(s,'const baseVisible = (DB.handover || []).filter(h => admin || isHandoverRelevantForCurrentUser(h, false) || (currentUser && h.author === currentUser.name));','const allCandidate = (DB.handover || []).filter(h => admin || isHandoverRelevantForCurrentUser(h, false) || (currentUser && h.author === currentUser.name));\n  const expiredCnt = allCandidate.filter(h => isStaffHandoverExpired7d(h)).length;\n  const baseVisible = (admin && window._showExpiredStaffHo) ? allCandidate : allCandidate.filter(h => !isStaffHandoverExpired7d(h));')

s=rp(s,'  if (wdBar) {\n    wdBar.style.display = admin ? "flex" : "none";','  let expToggle = document.getElementById("hoExpiredToggleBar");\n  if (!expToggle && wdBar && wdBar.parentNode) {\n    expToggle = document.createElement("div");\n    expToggle.id = "hoExpiredToggleBar";\n    expToggle.style.cssText = "margin:4px 0 8px 0;display:none;";\n    wdBar.parentNode.insertBefore(expToggle, wdBar.nextSibling);\n  }\n  if (expToggle) {\n    expToggle.style.display = (admin && expiredCnt > 0) ? "block" : "none";\n    expToggle.innerHTML = `<button type="button" class="btn-xs" onclick="window._showExpiredStaffHo=!window._showExpiredStaffHo;renderHandover();">${window._showExpiredStaffHo ? "7일 지난 근무자 전달 숨기기" : "7일 지난 근무자 전달 보기 (" + expiredCnt + "건)"}</button>`;\n  }\n  if (wdBar) {\n    wdBar.style.display = admin ? "flex" : "none";')

open(p,"w",encoding="utf-8").write(s)
print("280 ok")

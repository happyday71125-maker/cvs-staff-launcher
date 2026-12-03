import os,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:45]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
old_rel='''function isHandoverRelevantForCurrentUser(h, checkDateNow) {
  if (!h) return false;
  const target = String(h.targetWorker || "ALL").trim();
  const tDate = String(h.targetDate || "").trim();
  const today = todayStr();
  if (checkDateNow && tDate && tDate > today) return false;
  if (!currentUser) return true;
  if (isAdmin()) {
    return !target || target === "ALL" || target === "관리자" || target === currentUser.name;
  }
  return !target || target === "ALL" || target === currentUser.name;
}'''
new_rel='''function hasUserConfirmedHandover(h, userName) {
  if (!h || !h.confirmedBy) return false;
  const raw = String(h.confirmedBy).trim();
  if (!raw) return false;
  if (!userName) return true;
  const target = String(h.targetWorker || "ALL").trim();
  if (target === "관리자" && isAdmin()) return true;
  return raw.split(",").some(x => x.trim().startsWith(userName + " ") || x.trim() === userName);
}
function isHandoverRelevantForCurrentUser(h, checkDateNow) {
  if (!h) return false;
  const target = String(h.targetWorker || "ALL").trim();
  const tDate = String(h.targetDate || "").trim();
  const today = todayStr();
  if (checkDateNow && tDate && tDate > today) return false;
  if (!currentUser) return true;
  if (isAdmin()) return true;
  if (!target || target === "ALL") return true;
  if (target.startsWith("일부:")) {
    const names = target.slice(3).split(",").map(x => x.trim()).filter(Boolean);
    return names.includes(currentUser.name);
  }
  return target === currentUser.name;
}'''
s=rp(s,old_rel,new_rel)
s=rp(s,'const whoTxt = (!target || target === "ALL") ? "전체공통" : `👉 ${target}`;','const whoTxt = (!target || target === "ALL") ? "📢 전체공통" : (target.startsWith("일부:") ? `👥 일부(${target.slice(3)})` : `👉 ${target}`);')
s=rp(s,'item.confirmedBy = currentUser.name + " (" + nowTimeStr() + ")";','const tag = currentUser.name + " (" + nowTimeStr() + ")";\n    const list = String(item.confirmedBy || "").split(",").map(x => x.trim()).filter(Boolean);\n    if (!list.some(x => x.startsWith(currentUser.name + " ") || x === currentUser.name)) list.push(tag);\n    item.confirmedBy = list.join(", ");')
s=rp(s,'function getUnconfirmedHandoverCount(){return(DB.handover||[]).filter(h=>!h.confirmedBy&&(typeof isHandoverRelevantForCurrentUser!=="function"||isHandoverRelevantForCurrentUser(h,true))).length;}','function getUnconfirmedHandoverCount(){const nm=currentUser?currentUser.name:"";return(DB.handover||[]).filter(h=>!hasUserConfirmedHandover(h,nm)&&(typeof isHandoverRelevantForCurrentUser!=="function"||isHandoverRelevantForCurrentUser(h,true))).length;}')
s=rp(s,'const hos=(DB.handover||[]).filter(h=>!h.confirmedBy&&isHandoverRelevantForCurrentUser(h,true))','const _unm=currentUser?currentUser.name:"";const hos=(DB.handover||[]).filter(h=>!hasUserConfirmedHandover(h,_unm)&&isHandoverRelevantForCurrentUser(h,true))')
s=rp(s,'if (elC) elC.textContent = (DB.handover||[]).filter(h=>!h.confirmedBy&&isHandoverRelevantForCurrentUser(h,true)).length + "건";','if (elC) elC.textContent = getUnconfirmedHandoverCount() + "건";')
s=rp(s,'const un=all.filter(h=>!h.confirmedBy&&isHandoverRelevantForCurrentUser(h,true));const dn=all.filter(h=>h.confirmedBy).slice(0,5);','const _nm=currentUser?currentUser.name:"";const un=all.filter(h=>!hasUserConfirmedHandover(h,_nm)&&isHandoverRelevantForCurrentUser(h,true));const dn=all.filter(h=>hasUserConfirmedHandover(h,_nm)).slice(0,8);')
s=rp(s,'function openHandoverQuickPopup(){','function openHandoverQuickPopup(isReminder){window._lastHoRemindAt=Date.now();')
s=rp(s,'if(t)t.textContent=un.length?`📝 미확인 인수인계 (${un.length}건)`:`📝 인수인계 · 전달사항`;','if(t)t.textContent=isReminder?"🔔 30분 정기 인수인계 재확인":(un.length?`📝 미확인 인수인계 (${un.length}건)`:`📝 인수인계 · 전달사항`);')
s=rp(s,'function closeHandoverQuickPopup(){','function closeHandoverQuickPopup(){window._lastHoRemindAt=Date.now();')
open(p,"w",encoding="utf-8").write(s)
print("210b ok")

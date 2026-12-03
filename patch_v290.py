import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:45]))

# 1. Bump versionCode 32 / versionName 2.9.0
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 32',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.9.0"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)

# 2. Fix Android status bar notification text in BgSyncService.kt (remove 매장 톡방)
bg_p=os.path.join(R,"app/src/main/java/com/cvs/stafflauncher/BgSyncService.kt")
if os.path.exists(bg_p):
    bg=open(bg_p,encoding="utf-8").read()
    bg=bg.replace('"매장 톡방 새 메시지"','"인수인계 · 업무 알림"')
    bg=bg.replace('"매장 톡방 긴급 알림"','"매장 긴급 알림"')
    bg=bg.replace('.setContentTitle("매장 톡방 · 알림 대기 중")','.setContentTitle("세븐일레븐 근무 런처 · 알림 대기 중")')
    bg=bg.replace('"💬 매장 톡방 (${normal.size}건)"','"인수인계 새 알림 (${normal.size}건)"')
    bg=bg.replace('text, "chat")','text, "handover")')
    open(bg_p,"w",encoding="utf-8").write(bg)

# 3. Patch index.html: PIN check on handover delete + configurable auto-hide days (3/7/14/30/OFF) synced to App_Settings
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()

old_del='''function deleteHandover(id) {
  const item = DB.handover.find(h => h.id === id);
  if (!item) return;
  if (!isAdmin() && !(currentUser && item.author === currentUser.name)) return notify("작성자 본인 또는 관리자만 삭제할 수 있습니다.");
  if (!confirm("이 전달사항을 삭제할까요?")) return;
  DB.handover = DB.handover.filter(h => h.id !== id);
  saveDB();
  syncTableToGoogle("Handover", DB.handover).catch(() => {});
  updateHomeBadges();
  renderHandover();
}'''
new_del='''function deleteHandover(id) {
  const item = DB.handover.find(h => h.id === id);
  if (!item) return;
  const admin = isAdmin();
  if (!admin && !(currentUser && item.author === currentUser.name)) return notify("작성자 본인 또는 관리자만 삭제할 수 있습니다.");
  const doDel = () => {
    DB.handover = DB.handover.filter(h => h.id !== id);
    saveDB();
    syncTableToGoogle("Handover", DB.handover).catch(() => {});
    updateHomeBadges();
    renderHandover();
    notify("전달사항이 삭제되었습니다.");
  };
  if (admin && typeof verifyAdminPin === "function") {
    verifyAdminPin("전달사항 삭제", doDel);
  } else {
    const pin = prompt("삭제하려면 본인 PIN 번호 4자리를 입력하세요.");
    if (pin === null) return;
    if (String(pin).trim() !== String(currentUser ? currentUser.pin : "")) return notify("PIN 번호가 일치하지 않습니다.");
    doDel();
  }
}'''
s=rp(s,old_del,new_del)

# Configurable auto-hide days in isStaffHandoverExpired7d
s=rp(s,'  return Math.floor((todayTs - itemTs) / 86400000) >= 7;','  const lim = typeof getHandoverAutoHideDays === "function" ? getHandoverAutoHideDays() : 7;\n  if (!lim || lim <= 0) return false;\n  return Math.floor((todayTs - itemTs) / 86400000) >= lim;')
s=rp(s,'"7일 지난 근무자 전달 숨기기" : "7일 지난 근무자 전달 보기 ("','(getHandoverAutoHideDays()+"일 지난 근무자 전달 숨기기") : (getHandoverAutoHideDays()+"일 지난 근무자 전달 보기 (")')

# Add auto-hide days selector right next to hoRemindMinSel
s=rp(s,'<select id="hoRemindMinSel"','<select id="hoAutoHideSel" class="btn-xs" style="display:none;padding:3px 6px;" onchange="setHandoverAutoHideDays(this.value)" title="근무자 전달 자동 숨김 기간"><option value="3">보관 3일</option><option value="7">보관 7일</option><option value="14">보관 14일</option><option value="30">보관 30일</option><option value="0">숨김 끔</option></select><select id="hoRemindMinSel"')
s=rp(s,'if (rs) { rs.style.display = ad ? "inline-block" : "none";','const hs = document.getElementById("hoAutoHideSel");\n      if (hs) { hs.style.display = ad ? "inline-block" : "none"; hs.value = String(getHandoverAutoHideDays()); }\n      if (rs) { rs.style.display = ad ? "inline-block" : "none";')

# Sync handoverAutoHideDays in App_Settings
s=rp(s,'{ key: "handoverRemindMin", value: String(getHandoverRemindMin()), updatedAt: todayStr() + " " + nowTimeStr() }','{ key: "handoverRemindMin", value: String(getHandoverRemindMin()), updatedAt: todayStr() + " " + nowTimeStr() },\n    { key: "handoverAutoHideDays", value: String(getHandoverAutoHideDays()), updatedAt: todayStr() + " " + nowTimeStr() }')
s=rp(s,'} else if (r.key === "handoverRemindMin") {\n      const m = Number(r.value); if (!isNaN(m)) DB.settings.handoverRemindMin = m;\n    }','} else if (r.key === "handoverRemindMin") {\n      const m = Number(r.value); if (!isNaN(m)) DB.settings.handoverRemindMin = m;\n    } else if (r.key === "handoverAutoHideDays") {\n      const d = Number(r.value); if (!isNaN(d)) DB.settings.handoverAutoHideDays = d;\n    }')

js290='''<script id="sevModernV290Js">
function getHandoverAutoHideDays(){
  const v = DB.settings && DB.settings.handoverAutoHideDays !== undefined ? Number(DB.settings.handoverAutoHideDays) : 7;
  return isNaN(v) ? 7 : v;
}
function setHandoverAutoHideDays(val){
  if (!isAdmin()) return;
  const d = Number(val);
  DB.settings = DB.settings || {};
  DB.settings.handoverAutoHideDays = isNaN(d) ? 7 : d;
  saveDB();
  if (typeof syncAppSettingsToGoogle === "function") syncAppSettingsToGoogle();
  renderHandover();
  if (typeof renderHomeHeroCards === "function") renderHomeHeroCards();
  notify(d > 0 ? `근무자 전달사항이 ${d}일 후 자동 숨김으로 설정되었습니다.` : "근무자 전달사항 자동 숨김이 꺼졌습니다.");
}
</script>'''
if 'id="sevModernV290Js"' not in s: s=s.replace("</body>",js290+"\n</body>",1)
open(p,"w",encoding="utf-8").write(s)
print("290 ok")

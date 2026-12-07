import os, sys, re

root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")

# 1. Bump versionCode 38 / versionName "3.1.2"
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 38", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.1.2"', g)
open(gp, "w", encoding="utf-8").write(g)

# 2. Patch index.html
h = open(hp, encoding="utf-8").read()

# Fix updateHomeBadges() to use per-user confirmation + strict popup target
h = h.replace(
    'const unconfirmed = (DB.handover || []).filter(h => !h.confirmedBy && (typeof isHandoverRelevantForCurrentUser !== "function" || isHandoverRelevantForCurrentUser(h, true))).length;',
    'const _uNm = currentUser ? currentUser.name : ""; const unconfirmed = (DB.handover || []).filter(h => !hasUserConfirmedHandover(h, _uNm) && (typeof isHandoverPopupTargetForCurrentUser === "function" ? isHandoverPopupTargetForCurrentUser(h, true) : isHandoverRelevantForCurrentUser(h, true))).length;'
)

# Fix 30-min reminder timer to use strict popup target
h = h.replace(
    'const rel=(DB.handover||[]).filter(h=>isHandoverRelevantForCurrentUser(h,true));',
    'const rel=(DB.handover||[]).filter(h=>(typeof isHandoverPopupTargetForCurrentUser==="function"?isHandoverPopupTargetForCurrentUser(h,true):isHandoverRelevantForCurrentUser(h,true)));'
)

V312_SNIPPET = r"""<script id="v312-script">
(function(){
  window.isHandoverPopupTargetForCurrentUser = function(h, checkDateNow){
    if (!h) return false;
    if (!window._showExpiredStaffHo && typeof isStaffHandoverExpired7d === "function" && isStaffHandoverExpired7d(h)) return false;
    const target = String(h.targetWorker || "ALL").trim();
    const tDate = String(h.targetDate || "").trim();
    const today = todayStr();
    if (checkDateNow && tDate && tDate > today) return false;
    if (!currentUser) return false;
    if (!target || target === "ALL") return true;
    if (target === "관리자") return isAdmin();
    if (target.startsWith("일부:")) {
      const names = target.slice(3).split(",").map(x => x.trim()).filter(Boolean);
      return names.includes(currentUser.name);
    }
    return target === currentUser.name;
  };

  window.checkUnreadHandoverBriefing = function(){
    if (!currentUser) return;
    window._lastHoRemindAt = Date.now();
    const myName = currentUser.name;
    const unread = (DB.handover || []).filter(h =>
      !hasUserConfirmedHandover(h, myName) && isHandoverPopupTargetForCurrentUser(h, true)
    );
    if (!unread.length) return;
    const listEl = document.getElementById("briefingList");
    if (listEl) {
      listEl.innerHTML = unread.map(h => `
        <div style="padding:10px 4px;border-bottom:1px solid var(--border);">
          <span class="badge" style="background:${h.type === '소모품부족' ? 'var(--danger)' : 'var(--primary)'};">${esc(h.type)}</span>
          ${formatHandoverTargetBadge(h)}${h.targetWeekday ? `<span class="badge" style="background:#0F766E;">${esc(h.targetWeekday)}요일</span>` : ""}
          <span style="font-size:12px;color:var(--muted);">${esc(h.createdAt)} · ${esc(h.author)}</span>
          <div style="font-size:14.5px;font-weight:700;margin-top:5px;line-height:1.45;white-space:pre-wrap;word-break:break-word;">${esc(h.content)}</div>
          ${h.photoUrl ? `<div style="margin-top:5px;"><img src="${esc(h.photoUrl)}" style="max-width:100%;max-height:160px;border-radius:8px;cursor:pointer;" onclick="openPhotoViewer('${esc(h.photoUrl)}','인수인계 사진')" /></div>` : ""}
        </div>
      `).join("");
    }
    const modalEl = document.getElementById("briefingModal");
    if (modalEl) modalEl.classList.add("open");
  };

  window.confirmAllBriefing = function(){
    if (!currentUser) return;
    const myName = currentUser.name;
    const stamp = myName + " (" + nowTimeStr() + ")";
    (DB.handover || []).forEach(h => {
      if (!hasUserConfirmedHandover(h, myName) && isHandoverPopupTargetForCurrentUser(h, true)) {
        const list = String(h.confirmedBy || "").split(",").map(x => x.trim()).filter(Boolean);
        if (!list.some(x => x.startsWith(myName + " ") || x === myName)) list.push(stamp);
        h.confirmedBy = list.join(", ");
      }
    });
    saveDB();
    syncTableToGoogle("Handover", DB.handover).catch(() => {});
    const modalEl = document.getElementById("briefingModal");
    if (modalEl) modalEl.classList.remove("open");
    updateHomeBadges();
    if (currentScreen === "handover") renderHandover();
    notify("전달사항 숙지 확인이 기록되었습니다.");
  };

  const _origOpenHoQuick = window.openHandoverQuickPopup;
  if (typeof _origOpenHoQuick === "function") {
    window.openHandoverQuickPopup = function(isReminder){
      const _origRel = window.isHandoverRelevantForCurrentUser;
      window.isHandoverRelevantForCurrentUser = window.isHandoverPopupTargetForCurrentUser;
      try { return _origOpenHoQuick(isReminder); }
      finally { window.isHandoverRelevantForCurrentUser = _origRel; }
    };
  }

  window.getUnconfirmedHandoverCount = function(){
    const nm = currentUser ? currentUser.name : "";
    if (!nm) return 0;
    return (DB.handover || []).filter(h => !hasUserConfirmedHandover(h, nm) && isHandoverPopupTargetForCurrentUser(h, true)).length;
  };
  const _origRenderHero = window.renderHomeHeroCards;
  if (typeof _origRenderHero === "function") {
    window.renderHomeHeroCards = function(){
      const _origRel = window.isHandoverRelevantForCurrentUser;
      window.isHandoverRelevantForCurrentUser = window.isHandoverPopupTargetForCurrentUser;
      try { return _origRenderHero(); }
      finally { window.isHandoverRelevantForCurrentUser = _origRel; }
    };
  }
})();
</script>"""

if 'id="v312-script"' not in h:
    h = h.replace("</body>", V312_SNIPPET + "\n</body>", 1)

open(hp, "w", encoding="utf-8").write(h)
print("v3.1.2 patch applied successfully.")

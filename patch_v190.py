#!/usr/bin/env python3
import os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."

def sub_once(text, pattern, repl, label):
    new_text, n = re.subn(pattern, lambda m: repl, text, count=1, flags=re.S)
    if n == 0:
        raise RuntimeError(f"Regex anchor not found for [{label}]")
    return new_text

def patch_build_gradle():
    p = os.path.join(ROOT, "app/build.gradle")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"versionCode\s+\d+", "versionCode 13", s)
    s = re.sub(r'versionName\s+"[^"]+"', 'versionName "1.9.0"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_main_activity():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'"1\.\d+\.\d+ \(Build \d+\)"', '"1.9.0 (Build 13)"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_index_html():
    p = os.path.join(ROOT, "app/src/main/assets/www/index.html")
    s = open(p, encoding="utf-8").read()
    if "staffQuickAttBar" in s:
        return

    s = re.sub(r'Web Preview 1\.\d+\.\d+', 'Web Preview 1.9.0', s)

    s = sub_once(
        s,
        r'\.login-avatar \{[^\}]*\}',
        '''.login-avatar { width: 32px; height: 32px; border-radius: 999px; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 13px; color: #FFFFFF; flex-shrink: 0; }
  .staff-att-sticky {
    position: sticky; top: 0; z-index: 28;
    background: #FFFFFF; border-bottom: 1.5px solid #E2E8F0;
    padding: 8px 12px 9px; box-shadow: 0 3px 10px rgba(15, 23, 42, 0.06);
    display: none;
  }
  .staff-att-meta { display: flex; justify-content: space-between; align-items: center; font-size: 12px; font-weight: 800; color: #334155; margin-bottom: 6px; gap: 6px; }
  .staff-att-btns { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  .btn-att-big {
    padding: 13px 10px; border-radius: 12px; border: none;
    font-size: 16px; font-weight: 900; cursor: pointer;
    display: flex; align-items: center; justify-content: center; gap: 6px;
    transition: transform 0.1s, opacity 0.15s;
  }
  .btn-att-big:active { transform: scale(0.98); }
  .btn-att-in { background: #16A34A; color: #FFFFFF; box-shadow: 0 4px 10px rgba(22, 163, 74, 0.28); }
  .btn-att-in.pulse { animation: attPulse 1.6s infinite; }
  .btn-att-out { background: #DC2626; color: #FFFFFF; box-shadow: 0 4px 10px rgba(220, 38, 38, 0.25); }
  .btn-att-dim { background: #E2E8F0 !important; color: #94A3B8 !important; box-shadow: none !important; animation: none !important; }
  @keyframes attPulse { 0%, 100% { box-shadow: 0 0 0 0 rgba(22,163,74,0.45); } 50% { box-shadow: 0 0 0 8px rgba(22,163,74,0); } }
  .staff-att-opts { display: none; margin-top: 8px; padding-top: 8px; border-top: 1px dashed #CBD5E1; }
  .next-task-card {
    display: none; align-items: center; justify-content: space-between; gap: 10px;
    background: linear-gradient(135deg, #F0FDF4 0%, #DCFCE7 100%);
    border: 1.5px solid #86EFAC; border-radius: 12px;
    padding: 10px 13px; margin-bottom: 10px; cursor: pointer;
  }
  .admin-kpi-bar {
    display: none; grid-template-columns: repeat(4, 1fr); gap: 6px;
    margin-bottom: 12px;
  }
  .admin-kpi-item {
    background: #FFFFFF; border: 1.5px solid #E2E8F0; border-radius: 12px;
    padding: 9px 6px; text-align: center; cursor: pointer;
    box-shadow: 0 2px 6px rgba(15,23,42,0.04);
  }
  .admin-kpi-val { font-size: 17px; font-weight: 900; color: #0F172A; line-height: 1.2; }
  .admin-kpi-lbl { font-size: 11px; font-weight: 700; color: #64748B; margin-top: 3px; }
  .staff-sub-strip {
    display: none; flex-wrap: wrap; gap: 6px; margin-top: 12px;
    padding: 10px; background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 12px;
  }
  .staff-sub-btn {
    flex: 1 1 auto; min-width: 78px; padding: 8px 8px; border-radius: 9px;
    border: 1px solid #CBD5E1; background: #FFFFFF; color: #334155;
    font-size: 12px; font-weight: 800; cursor: pointer; text-align: center;
  }''',
        "v1.9.0 CSS",
    )

    s = sub_once(
        s,
        r'<main id="screen-home" class="screen active">',
        '''<div id="staffQuickAttBar" class="staff-att-sticky">
  <div class="staff-att-meta">
    <span id="staffQuickAttStatus">미출근 · 출근 버튼을 눌러 근무를 시작하세요</span>
    <button type="button" class="btn-xs" style="padding:3px 8px;font-size:11px;" onclick="toggleStaffAttOptions()">옵션▾</button>
  </div>
  <div class="staff-att-btns">
    <button type="button" id="btnQuickClockIn" class="btn-att-big btn-att-in" onclick="quickStaffClockIn()">🟢 출근하기</button>
    <button type="button" id="btnQuickClockOut" class="btn-att-big btn-att-out btn-att-dim" onclick="quickStaffClockOut()">🔴 퇴근하기</button>
  </div>
  <div id="staffQuickAttOpts" class="staff-att-opts">
    <div class="row" style="margin-bottom:6px;">
      <select id="quickAttType" class="input" style="margin:0;padding:6px 8px;font-size:12.5px;" onchange="document.getElementById('quickAttSubTarget').style.display=this.value==='대타'?'block':'none';">
        <option value="정규">정규 근무</option>
        <option value="대타">대타 근무</option>
        <option value="연장">연장 근무</option>
      </select>
      <select id="quickAttSubTarget" class="input" style="margin:0;padding:6px 8px;font-size:12.5px;display:none;"></select>
    </div>
    <input id="quickAttNote" class="input" style="margin:0;padding:6px 8px;font-size:12.5px;" placeholder="출근 메모 (선택, 예: 조기 출근 등)" />
  </div>
</div>

<main id="screen-home" class="screen active">''',
        "staffQuickAttBar HTML",
    )

    s = sub_once(
        s,
        r'<div class="launcher-grid" id="homeLauncherGrid">',
        '''  <div id="adminOverviewBar" class="admin-kpi-bar">
    <div class="admin-kpi-item" onclick="go('attendance')">
      <div class="admin-kpi-val" id="kpiActiveCount" style="color:#16A34A;">0명</div>
      <div class="admin-kpi-lbl">🟢 출근중</div>
    </div>
    <div class="admin-kpi-item" onclick="go('checklist')">
      <div class="admin-kpi-val" id="kpiTaskPct" style="color:#2563EB;">0%</div>
      <div class="admin-kpi-lbl">✅ 오늘 업무</div>
    </div>
    <div class="admin-kpi-item" onclick="go('expiry')">
      <div class="admin-kpi-val" id="kpiExpiryCount" style="color:#D97706;">0건</div>
      <div class="admin-kpi-lbl">🗑️ 폐기 임박</div>
    </div>
    <div class="admin-kpi-item" onclick="go('chat')">
      <div class="admin-kpi-val" id="kpiUnreadChat" style="color:#DC2626;">0건</div>
      <div class="admin-kpi-lbl">💬 미읽음 톡</div>
    </div>
  </div>

  <div id="staffNextTaskCard" class="next-task-card" onclick="go('checklist')">
    <div style="min-width:0;flex:1;">
      <div id="staffNextTaskTitle" style="font-size:13.5px;font-weight:900;color:#14532D;">📌 지금 할 일 확인 중...</div>
      <div id="staffNextTaskSub" style="font-size:12px;color:#166534;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;"></div>
    </div>
    <span style="font-size:13px;font-weight:900;color:#15803D;white-space:nowrap;">바로가기 ›</span>
  </div>

  <div class="launcher-grid" id="homeLauncherGrid">''',
        "adminOverviewBar & staffNextTaskCard HTML",
    )

    s = sub_once(
        s,
        r'<!-- 관리자 로그인 시에만 노출되는 외부 앱 홈 고정 바 -->',
        '''<div id="staffSubStrip" class="staff-sub-strip">
    <button type="button" class="staff-sub-btn" onclick="go('handover')">📝 인수인계</button>
    <button type="button" class="staff-sub-btn" onclick="go('shelves')">🧃 진열대</button>
    <button type="button" class="staff-sub-btn" onclick="go('alarms')">🔔 알람·TTS</button>
    <button type="button" class="staff-sub-btn" onclick="go('records')">📊 내 기록</button>
    <button type="button" class="staff-sub-btn" onclick="go('sync')">☁️ 연동·알림</button>
  </div>

  <!-- 관리자 로그인 시에만 노출되는 외부 앱 홈 고정 바 -->''',
        "staffSubStrip HTML",
    )

    s = sub_once(
        s,
        r'<div id="overdueShiftBanner" class="overdue-banner" onclick="go\(\'attendance\'\)"></div>',
        '<div id="overdueShiftBanner" class="overdue-banner" onclick="if(isAdmin()){go(\'attendance\');}else{quickStaffClockOut();}"></div>',
        "overdueShiftBanner onclick",
    )

    s = sub_once(
        s,
        r'  if \(\(currentScreen === "admin" \|\| currentScreen === "apps"\) && !isAdmin\(\)\) \{\s*currentScreen = "home";\s*\}',
        '''  if ((currentScreen === "admin" || currentScreen === "apps" || currentScreen === "attendance") && !isAdmin()) {
    currentScreen = "home";
  }
  if (!isAdmin() && !getActiveShiftRecord()) {
    currentScreen = "home";
  }''',
        "submitLogin screen routing",
    )

    s = sub_once(
        s,
        r'  refreshDeviceHud\(\);\s*\}',
        '''  if (typeof refreshStaffAndAdminHomeWidgets === "function") refreshStaffAndAdminHomeWidgets();
  refreshDeviceHud();
}''',
        "refreshAdminVisibility hook",
    )

    s = sub_once(
        s,
        r'  const badgeHandover = document\.getElementById\("badgeHandover"\);\s*if \(badgeHandover\) \{\s*badgeHandover\.style\.display = unconfirmed > 0 \? "inline-block" : "none";\s*badgeHandover\.textContent = "미확인 " \+ unconfirmed;\s*\}',
        '''  const badgeHandover = document.getElementById("badgeHandover");
  if (badgeHandover) {
    badgeHandover.style.display = unconfirmed > 0 ? "inline-block" : "none";
    badgeHandover.textContent = "미확인 " + unconfirmed;
  }
  if (typeof refreshStaffAndAdminHomeWidgets === "function") refreshStaffAndAdminHomeWidgets();''',
        "updateHomeBadges hook",
    )

    m_co = re.search(r'function doClockOut\(\)\s*\{.*?\n\}', s, re.S)
    if not m_co:
        raise RuntimeError("Anchor not found for [doClockOut]")

    add_att_js = '''

function toggleStaffAttOptions() {
  const el = document.getElementById("staffQuickAttOpts");
  if (!el) return;
  const open = el.style.display !== "block";
  el.style.display = open ? "block" : "none";
  if (open) {
    const subSel = document.getElementById("quickAttSubTarget");
    if (subSel) {
      subSel.innerHTML = DB.users.filter(u => u.active && u.role !== "admin")
        .map(u => `<option value="${esc(u.name)}">${esc(u.name)} 대타</option>`).join("");
    }
  }
}

function getUnfinishedStaffShiftTasks() {
  if (!currentUser) return [];
  const today = todayStr();
  const myShift = currentUser.defaultShift || "오픈";
  const myTasks = (DB.tasks || []).filter(t => t.shift === myShift || t.shift === "공통");
  return myTasks
    .filter(t => !findTodayTaskLog(today, t))
    .sort((a, b) => String(a.time || "99:99").localeCompare(String(b.time || "99:99")));
}

function quickStaffClockIn() {
  if (!currentUser) return openLoginModal();
  const existing = getActiveShiftRecord();
  if (existing) {
    notify(`이미 출근 중입니다 (${existing.clockIn}~).`);
    return;
  }
  const typeEl = document.getElementById("quickAttType");
  const subEl = document.getElementById("quickAttSubTarget");
  const noteEl = document.getElementById("quickAttNote");
  const type = typeEl ? typeEl.value : "정규";
  const subTarget = (type === "대타" && subEl) ? subEl.value : "";
  const note = noteEl ? noteEl.value.trim() : "";

  const today = todayStr();
  const rawIn = nowTimeStr();
  const stdIn = normalizeOnTheHour(rawIn);
  const rec = {
    id: "att_" + Date.now(),
    date: today,
    dayOfWeek: getDayOfWeekKor(today),
    workerName: currentUser.name,
    type,
    subTarget,
    clockIn: stdIn,
    clockOut: "",
    rawClockIn: rawIn,
    rawClockOut: "",
    hours: 0,
    note
  };
  DB.attendance.unshift(rec);
  if (noteEl) noteEl.value = "";
  const optBox = document.getElementById("staffQuickAttOpts");
  if (optBox) optBox.style.display = "none";
  saveDB();
  pushSingleRow("Attendance", rec);
  updateHomeBadges();
  notify(rawIn !== stdIn ? `🟢 출근 완료 (${rawIn} → 정시 ${stdIn} 인정)` : `🟢 출근 완료 (${stdIn})`);

  if (!isAdmin()) {
    go("checklist");
  }
  checkUnreadHandoverBriefing();
}

function quickStaffClockOut() {
  if (!currentUser) return openLoginModal();
  const rec = getActiveShiftRecord();
  if (!rec) {
    notify("진행 중인 출근 기록이 없습니다. 먼저 출근해 주세요.");
    return;
  }
  const unfinished = getUnfinishedStaffShiftTasks();
  if (unfinished.length > 0) {
    const previewList = unfinished.slice(0, 5).map(t =>
      `<li style="margin-bottom:4px;"><strong>[${esc(t.time || "-")}]</strong> ${esc(t.title)} ${t.requirePhoto ? '<span class="badge badge-danger" style="font-size:10px;">📸 사진필수</span>' : ''}</li>`
    ).join("");
    const extraTxt = unfinished.length > 5 ? `<div style="font-size:12px;color:#64748B;">외 ${unfinished.length - 5}건 더 있음</div>` : "";
    openEditorModal("미완료 업무 확인 후 퇴근", `
      <div style="background:#FFFBEB;border:1px solid #FCD34D;border-radius:10px;padding:10px;font-size:13px;color:#92400E;margin-bottom:10px;">
        <strong>⚠️ 아직 완료하지 않은 업무가 ${unfinished.length}건 있습니다.</strong><br>
        확인 후 그대로 퇴근하시겠습니까?
      </div>
      <ul style="margin:0 0 10px;padding-left:18px;font-size:13px;color:#1E293B;">${previewList}</ul>
      ${extraTxt}
      <button type="button" class="btn btn-outline" style="width:100%;margin-bottom:6px;" onclick="closeEditorModal();go('checklist');">📸 미완료 업무 보러가기</button>
    `, function() {
      closeEditorModal();
      doClockOut();
    });
    const saveBtn = document.querySelector("#editorModal .btn:not(.btn-gray):not(.btn-outline)");
    if (saveBtn) saveBtn.textContent = "🔴 그래도 퇴근하기";
    return;
  }
  doClockOut();
}

function formatElapsedShiftText(rec) {
  try {
    const baseTime = rec.rawClockIn || rec.clockIn || "00:00";
    const parts = String(baseTime).split(":").map(Number);
    const dParts = String(rec.date || todayStr()).split("-").map(Number);
    const startDt = new Date(dParts[0], dParts[1] - 1, dParts[2], parts[0] || 0, parts[1] || 0, 0);
    const diffMin = Math.max(0, Math.floor((Date.now() - startDt.getTime()) / 60000));
    const hh = Math.floor(diffMin / 60);
    const mm = diffMin % 60;
    return hh > 0 ? `${hh}시간 ${mm}분 경과` : `${mm}분 경과`;
  } catch (e) {
    return "근무 중";
  }
}

function refreshStaffAndAdminHomeWidgets() {
  const admin = isAdmin();
  const isStaff = Boolean(currentUser && !admin);

  const attBar = document.getElementById("staffQuickAttBar");
  if (attBar) {
    attBar.style.display = isStaff ? "block" : "none";
    if (isStaff) {
      const activeShift = getActiveShiftRecord();
      const stEl = document.getElementById("staffQuickAttStatus");
      const btnIn = document.getElementById("btnQuickClockIn");
      const btnOut = document.getElementById("btnQuickClockOut");
      if (activeShift) {
        if (stEl) stEl.innerHTML = `<span style="color:#16A34A;">🟢 근무중 · ${esc(activeShift.clockIn)} 출근 (${formatElapsedShiftText(activeShift)})</span>`;
        if (btnIn) { btnIn.classList.add("btn-att-dim"); btnIn.classList.remove("pulse"); }
        if (btnOut) { btnOut.classList.remove("btn-att-dim"); }
      } else {
        if (stEl) stEl.innerHTML = `<span style="color:#DC2626;">⚪ 미출근</span> · 출근 버튼을 눌러 근무를 시작하세요`;
        if (btnIn) { btnIn.classList.remove("btn-att-dim"); btnIn.classList.add("pulse"); }
        if (btnOut) { btnOut.classList.add("btn-att-dim"); }
      }
    }
  }

  const nextCard = document.getElementById("staffNextTaskCard");
  if (nextCard) {
    nextCard.style.display = isStaff ? "flex" : "none";
    if (isStaff) {
      const remain = getUnfinishedStaffShiftTasks();
      const tEl = document.getElementById("staffNextTaskTitle");
      const sEl = document.getElementById("staffNextTaskSub");
      if (remain.length > 0) {
        const next = remain[0];
        if (tEl) tEl.textContent = `📌 지금 할 일 · 남은 업무 ${remain.length}건`;
        if (sEl) sEl.textContent = `다음 ${next.time || ""} ${next.title}${next.requirePhoto ? " (📸 사진필수)" : ""}`;
      } else {
        if (tEl) tEl.textContent = `✅ 오늘 타임 업무를 모두 완료했습니다!`;
        if (sEl) sEl.textContent = `${currentUser.defaultShift || "담당"} 타임 + 공통 업무 완료`;
      }
    }
  }

  const kpiBar = document.getElementById("adminOverviewBar");
  if (kpiBar) {
    kpiBar.style.display = admin ? "grid" : "none";
    if (admin) {
      const activeCnt = getAllActiveShiftRecords().length;
      const today = todayStr();
      const totalTasks = (DB.tasks || []).length;
      const doneTasks = (DB.tasks || []).filter(t => Boolean(findTodayTaskLog(today, t))).length;
      const pct = totalTasks > 0 ? Math.round((doneTasks / totalTasks) * 100) : 100;
      const expCnt = (DB.expiryItems || []).filter(x => !x.done && String(x.expireDate || "") <= today).length;
      let unreadChat = 0;
      if (typeof getChatStaffUsers === "function" && typeof getChatRoomUnreadCount === "function") {
        getChatStaffUsers().forEach(u => { unreadChat += getChatRoomUnreadCount(u.id); });
      }
      const elA = document.getElementById("kpiActiveCount");
      const elT = document.getElementById("kpiTaskPct");
      const elE = document.getElementById("kpiExpiryCount");
      const elC = document.getElementById("kpiUnreadChat");
      if (elA) elA.textContent = activeCnt + "명";
      if (elT) elT.textContent = pct + "%";
      if (elE) elE.textContent = expCnt + "건";
      if (elC) elC.textContent = unreadChat + "건";
    }
  }

  const subStrip = document.getElementById("staffSubStrip");
  if (subStrip) {
    subStrip.style.display = isStaff ? "flex" : "none";
  }
}'''
    s = s[:m_co.end()] + add_att_js + s[m_co.end():]

    s = sub_once(
        s,
        r'function getCurrentUserHomeLayout\(\)\s*\{.*?function closeHomeEditModal\(\)\s*\{',
        '''const STAFF_CORE_TILE_ORDER = ["checklist", "expiry", "cash", "chat", "rules"];
const ADMIN_ONLY_TILES = ["admin", "attendance"];

function getCurrentUserHomeLayout() {
  const uid = currentUser ? currentUser.id : "_default";
  const admin = isAdmin();
  const saved = (DB.userHomeLayouts && DB.userHomeLayouts[uid]) ? DB.userHomeLayouts[uid] : null;
  const order = [];
  if (saved && Array.isArray(saved.order)) {
    saved.order.forEach(id => { if (DEFAULT_HOME_TILE_ORDER.includes(id) && !order.includes(id)) order.push(id); });
    DEFAULT_HOME_TILE_ORDER.forEach(id => { if (!order.includes(id)) order.push(id); });
    const hidden = Array.isArray(saved.hidden) ? saved.hidden.filter(id => DEFAULT_HOME_TILE_ORDER.includes(id)) : [];
    return { order, hidden };
  }
  if (!admin && currentUser) {
    STAFF_CORE_TILE_ORDER.forEach(id => order.push(id));
    DEFAULT_HOME_TILE_ORDER.forEach(id => { if (!order.includes(id)) order.push(id); });
    const hidden = DEFAULT_HOME_TILE_ORDER.filter(id => !STAFF_CORE_TILE_ORDER.includes(id));
    return { order, hidden };
  }
  DEFAULT_HOME_TILE_ORDER.forEach(id => order.push(id));
  return { order, hidden: [] };
}

function applyUserHomeLayout() {
  const grid = document.getElementById("homeLauncherGrid");
  if (!grid) return;
  const layout = getCurrentUserHomeLayout();
  const admin = isAdmin();
  layout.order.forEach(id => {
    const el = grid.querySelector(`[data-tile-id="${id}"]`);
    if (!el) return;
    grid.appendChild(el);
    if (ADMIN_ONLY_TILES.includes(id)) {
      el.style.display = (admin && !layout.hidden.includes(id)) ? "flex" : "none";
    } else {
      el.style.display = layout.hidden.includes(id) ? "none" : "flex";
    }
  });
}

function openHomeEditModal() {
  if (!currentUser) return openLoginModal();
  const cur = getCurrentUserHomeLayout();
  const admin = isAdmin();
  editingHomeDraft = {
    order: cur.order.filter(id => admin || !ADMIN_ONLY_TILES.includes(id)),
    hidden: cur.hidden.slice()
  };
  renderHomeEditList();
  document.getElementById("homeEditModal").classList.add("open");
}

function closeHomeEditModal() {''',
        "applyUserHomeLayout & openHomeEditModal",
    )

    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    patch_build_gradle()
    patch_main_activity()
    patch_index_html()
    print("v1.9.0 INTUITIVE UX PATCH COMPLETE!")

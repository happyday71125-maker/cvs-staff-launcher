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
    s = re.sub(r"versionCode\s+\d+", "versionCode 12", s)
    s = re.sub(r'versionName\s+"[^"]+"', 'versionName "1.8.3"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_main_activity():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'"1\.\d+\.\d+ \(Build \d+\)"', '"1.8.3 (Build 12)"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_index_html():
    p = os.path.join(ROOT, "app/src/main/assets/www/index.html")
    s = open(p, encoding="utf-8").read()
    if "matchesWorkerSearch" in s:
        return

    s = re.sub(r'Web Preview 1\.\d+\.\d+', 'Web Preview 1.8.3', s)

    s = sub_once(
        s,
        r'\.chat-room-chip \.room-unread \{[^\}]*\}',
        '''.chat-room-chip .room-unread { background: #EF4444; color: #FFFFFF; font-size: 11px; font-weight: 900; padding: 1px 6px; border-radius: 999px; }
  .wf-filter-bar { display: flex; gap: 5px; flex-wrap: nowrap; overflow-x: auto; padding-bottom: 6px; margin-bottom: 8px; }
  .wf-chip { padding: 5px 10px; border-radius: 999px; border: 1.5px solid #CBD5E1; background: #F8FAFC; color: #334155; font-size: 12px; font-weight: 800; white-space: nowrap; cursor: pointer; }
  .wf-chip.active { background: var(--primary); border-color: var(--primary); color: #FFFFFF; }
  .login-card-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; max-height: 220px; overflow-y: auto; padding: 2px; margin-bottom: 10px; }
  .login-user-card { display: flex; align-items: center; gap: 8px; padding: 10px 9px; border-radius: 12px; border: 2px solid #E2E8F0; background: #FFFFFF; cursor: pointer; text-align: left; transition: all 0.12s; }
  .login-user-card.selected { border-color: var(--primary); background: #F0FDF4; box-shadow: 0 0 0 2px rgba(22,163,74,0.18); }
  .login-avatar { width: 32px; height: 32px; border-radius: 999px; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 13px; color: #FFFFFF; flex-shrink: 0; }''',
        "worker finder CSS",
    )

    s = sub_once(
        s,
        r'<div id="chatRoomBar" class="chat-room-bar" style="display:none;"></div>',
        '''<input id="chatRoomSearchInput" class="input" style="display:none;margin-bottom:6px;padding:8px 10px;font-size:13px;" placeholder="🔍 근무자 이름·초성 검색 (예: ㄱㅂㅅ)" oninput="onChatRoomSearchInput(this.value)" />
    <div id="chatRoomBar" class="chat-room-bar" style="display:none;"></div>''',
        "chatRoomSearchInput HTML",
    )

    s = sub_once(
        s,
        r'<label>이름 선택</label>\s*<select id="loginUserSelect"></select>',
        '''<input type="hidden" id="loginUserSelect" value="" />
    <input id="loginSearchInput" class="input" style="margin-bottom:6px;padding:8px 10px;font-size:13.5px;" placeholder="🔍 이름 또는 초성 검색 (예: 김보성, ㄱㅂㅅ)" oninput="onLoginSearchInput(this.value)" />
    <div id="loginFilterBar" class="wf-filter-bar"></div>
    <div id="loginUserCards" class="login-card-grid"></div>''',
        "loginModal HTML",
    )

    s = sub_once(
        s,
        r'function selectLoginUserQuick\(userId\)\s*\{.*?function closeLoginModal\(\)\s*\{',
        '''const KO_CHOSEONG = ["ㄱ","ㄲ","ㄴ","ㄷ","ㄸ","ㄹ","ㅁ","ㅂ","ㅃ","ㅅ","ㅆ","ㅇ","ㅈ","ㅉ","ㅊ","ㅋ","ㅌ","ㅍ","ㅎ"];
function getKoreanChoseong(str) {
  let out = "";
  const s = String(str || "");
  for (let i = 0; i < s.length; i++) {
    const code = s.charCodeAt(i) - 0xAC00;
    if (code >= 0 && code <= 11171) {
      out += KO_CHOSEONG[Math.floor(code / 588)];
    } else {
      out += s[i].toLowerCase();
    }
  }
  return out;
}
function matchesWorkerSearch(name, query) {
  const q = String(query || "").trim().toLowerCase();
  if (!q) return true;
  const n = String(name || "").toLowerCase();
  if (n.includes(q)) return true;
  return getKoreanChoseong(name).includes(q);
}
function getCurrentTimeShift() {
  const h = new Date().getHours();
  if (h >= 6 && h < 14) return "오픈";
  if (h >= 14 && h < 22) return "미들";
  return "야간";
}
function getWorkerAvatarColor(u) {
  if (u.role === "admin") return "#15803D";
  const sh = String(u.defaultShift || "");
  if (sh.includes("오픈")) return "#D97706";
  if (sh.includes("미들")) return "#2563EB";
  if (sh.includes("야간")) return "#4F46E5";
  return "#0F766E";
}

let loginSearchQuery = "";
let loginFilterShift = "전체";

function onLoginSearchInput(val) {
  loginSearchQuery = val || "";
  renderLoginUserCards();
}
function setLoginFilterShift(sh) {
  loginFilterShift = sh || "전체";
  renderLoginFilterBar();
  renderLoginUserCards();
}
function renderLoginFilterBar() {
  const bar = document.getElementById("loginFilterBar");
  if (!bar) return;
  const cats = (DB.settings && Array.isArray(DB.settings.shiftCategories) && DB.settings.shiftCategories.length)
    ? DB.settings.shiftCategories : ["오픈", "미들", "야간"];
  const items = ["전체", "근무중", ...cats, "관리자"];
  bar.innerHTML = items.map(it =>
    `<button type="button" class="wf-chip ${loginFilterShift === it ? "active" : ""}" onclick="setLoginFilterShift('${esc(it)}')">${it === "근무중" ? "🟢 근무중" : esc(it)}</button>`
  ).join("");
}
function renderLoginUserCards() {
  const grid = document.getElementById("loginUserCards");
  const sel = document.getElementById("loginUserSelect");
  if (!grid || !sel) return;
  const activeNames = new Set(getAllActiveShiftRecords().map(a => a.workerName));
  const curTimeShift = getCurrentTimeShift();
  let users = DB.users.filter(u => u.active);
  if (loginFilterShift === "근무중") {
    users = users.filter(u => activeNames.has(u.name));
  } else if (loginFilterShift === "관리자") {
    users = users.filter(u => u.role === "admin");
  } else if (loginFilterShift !== "전체") {
    users = users.filter(u => u.role !== "admin" && u.defaultShift === loginFilterShift);
  }
  users = users.filter(u => matchesWorkerSearch(u.name, loginSearchQuery));
  users.sort((a, b) => {
    const aWork = activeNames.has(a.name) ? 0 : 1;
    const bWork = activeNames.has(b.name) ? 0 : 1;
    if (aWork !== bWork) return aWork - bWork;
    const aCur = (a.role !== "admin" && a.defaultShift === curTimeShift) ? 0 : 1;
    const bCur = (b.role !== "admin" && b.defaultShift === curTimeShift) ? 0 : 1;
    if (aCur !== bCur) return aCur - bCur;
    const aAdm = a.role === "admin" ? 1 : 0;
    const bAdm = b.role === "admin" ? 1 : 0;
    if (aAdm !== bAdm) return aAdm - bAdm;
    return String(a.name || "").localeCompare(String(b.name || ""), "ko");
  });
  if (!users.length) {
    grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;color:var(--muted);padding:18px 8px;font-size:13px;">조건에 맞는 근무자가 없습니다.</div>`;
    return;
  }
  if (!users.some(u => u.id === sel.value)) {
    sel.value = users[0].id;
  }
  const curSel = sel.value;
  grid.innerHTML = users.map(u => {
    const working = activeNames.has(u.name);
    const isNowShift = u.role !== "admin" && u.defaultShift === curTimeShift;
    const subTag = u.role === "admin" ? "관리자" : (u.defaultShift || "근무자");
    const initChar = String(u.name || "?").slice(0, 1);
    return `
      <button type="button" class="login-user-card ${u.id === curSel ? "selected" : ""}" onclick="selectLoginUserQuick('${esc(u.id)}')">
        <div class="login-avatar" style="background:${getWorkerAvatarColor(u)};">${esc(initChar)}</div>
        <div style="min-width:0;flex:1;">
          <div style="font-size:14px;font-weight:900;color:#0F172A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${esc(u.name)}</div>
          <div style="font-size:11.5px;color:#64748B;margin-top:2px;">
            ${working ? '<span style="color:#16A34A;font-weight:800;">🟢 근무중</span> · ' : (isNowShift ? '<span style="color:#2563EB;font-weight:800;">⭐ 현재</span> · ' : '')}${esc(subTag)}
          </div>
        </div>
      </button>
    `;
  }).join("");
}

function selectLoginUserQuick(userId) {
  const sel = document.getElementById("loginUserSelect");
  if (sel) sel.value = userId;
  renderLoginUserCards();
  const pinEl = document.getElementById("loginPinInput");
  if (pinEl) pinEl.focus();
}

function doLogoutOnly() {
  if (!currentUser) return openLoginModal();
  const prevName = currentUser.name;
  const stillWorking = Boolean(getActiveShiftRecord());
  currentUser = null;
  if (currentScreen === "admin" || currentScreen === "apps") currentScreen = "home";
  refreshAdminVisibility();
  updateHomeBadges();
  if (currentScreen === "attendance") renderAttendanceScreen();
  if (currentScreen === "sync") renderSyncScreen();
  openLoginModal();
  notify(stillWorking ? `${prevName}님 로그아웃 (동시근무 출근 상태는 유지됩니다)` : `${prevName}님 로그아웃되었습니다.`);
}

function openLoginModal() {
  loginSearchQuery = "";
  loginFilterShift = "전체";
  const sInp = document.getElementById("loginSearchInput");
  if (sInp) sInp.value = "";
  const sel = document.getElementById("loginUserSelect");
  if (currentUser && DB.users.some(u => u.id === currentUser.id && u.active)) {
    sel.value = currentUser.id;
  } else {
    const firstActive = DB.users.find(u => u.active);
    sel.value = firstActive ? firstActive.id : "";
  }
  renderLoginFilterBar();
  renderLoginUserCards();

  const activeWorkers = getAllActiveShiftRecords();
  const box = document.getElementById("loginActiveWorkersBox");
  if (box) {
    if (activeWorkers.length > 0) {
      box.style.display = "block";
      box.innerHTML = `<div style="font-weight:700;color:#1E40AF;margin-bottom:5px;">👥 현재 출근(동시근무) 중 · ${activeWorkers.length}명 (터치해 빠른 선택)</div>` +
        `<div style="display:flex;gap:5px;flex-wrap:wrap;">` +
        activeWorkers.map(a => {
          const matchedUser = DB.users.find(u => u.name === a.workerName && u.active);
          const clickAttr = matchedUser ? `onclick="selectLoginUserQuick('${esc(matchedUser.id)}')"` : "";
          return `<button type="button" class="btn-xs" style="background:#fff;border:1px solid #93C5FD;color:#1E3A8A;" ${clickAttr}>🟢 ${esc(a.workerName)} (${esc(a.clockIn)}~)</button>`;
        }).join("") + `</div>`;
    } else {
      box.style.display = "none";
      box.innerHTML = "";
    }
  }

  document.getElementById("loginPinInput").value = "";
  document.getElementById("loginCancelBtn").style.display = currentUser ? "block" : "none";
  const logoutBtn = document.getElementById("loginLogoutBtn");
  if (logoutBtn) logoutBtn.style.display = currentUser ? "block" : "none";
  document.getElementById("loginModal").classList.add("open");
}

function closeLoginModal() {''',
        "login modal JS",
    )

    s = sub_once(
        s,
        r'function renderChatRoomBar\(\)\s*\{.*?(?=\s*function openChatScreen\(\))',
        '''let chatRoomSearchQuery = "";
function onChatRoomSearchInput(val) {
  chatRoomSearchQuery = val || "";
  renderChatRoomBar();
}
function getChatRoomLatestTs(roomId) {
  let maxT = 0;
  (DB.chatMessages || []).forEach(m => {
    if (getMessageRoomId(m) === roomId) {
      const t = Number(m.timestampMs || 0);
      if (t > maxT) maxT = t;
    }
  });
  return maxT;
}
function renderChatRoomBar() {
  const header = document.getElementById("chatRoomHeader");
  const bar = document.getElementById("chatRoomBar");
  const searchInp = document.getElementById("chatRoomSearchInput");
  if (!header || !bar) return;
  if (!currentUser) {
    header.textContent = "🔒 로그인 후 1:1 톡방을 이용할 수 있습니다.";
    bar.style.display = "none";
    if (searchInp) searchInp.style.display = "none";
    return;
  }
  if (isAdmin()) {
    const allStaffs = getChatStaffUsers();
    const curRoom = getEffectiveChatRoomId();
    const curStaff = allStaffs.find(u => u.id === curRoom);
    header.textContent = curStaff
      ? `🔒 1:1 전용 대화방 · ${curStaff.name} 근무자님과의 대화`
      : "등록된 근무자가 없습니다. 관리자 설정에서 근무자를 추가해 주세요.";
    if (searchInp) searchInp.style.display = allStaffs.length ? "block" : "none";
    const filtered = allStaffs
      .filter(u => matchesWorkerSearch(u.name, chatRoomSearchQuery))
      .sort((a, b) => {
        const ua = getChatRoomUnreadCount(a.id);
        const ub = getChatRoomUnreadCount(b.id);
        if (ua !== ub) return ub - ua;
        const ta = getChatRoomLatestTs(a.id);
        const tb = getChatRoomLatestTs(b.id);
        if (ta !== tb) return tb - ta;
        return String(a.name || "").localeCompare(String(b.name || ""), "ko");
      });
    bar.style.display = allStaffs.length ? "flex" : "none";
    bar.innerHTML = filtered.length ? filtered.map(u => {
      const unread = getChatRoomUnreadCount(u.id);
      const isAct = u.id === curRoom;
      return `<button type="button" class="chat-room-chip ${isAct ? "active" : ""}" onclick="selectAdminChatRoom('${esc(u.id)}')">
        <span>👤 ${esc(u.name)}</span>
        ${unread > 0 ? `<span class="room-unread">${unread > 99 ? "99+" : unread}</span>` : ""}
      </button>`;
    }).join("") : `<span style="font-size:12.5px;color:var(--muted);padding:4px;">검색된 근무자가 없습니다.</span>`;
  } else {
    header.textContent = `🔒 관리자와의 1:1 전용 톡방 (${currentUser.name}님 전용 · 타 근무자 비공개)`;
    bar.style.display = "none";
    if (searchInp) searchInp.style.display = "none";
  }
}
''',
        "chatRoomBar search & sort",
    )

    s = sub_once(
        s,
        r'  if \(adminTab === "users"\) \{.*?(?=\s*\} else if \(adminTab === "tasks"\) \{)',
        '''  if (adminTab === "users") {
    if (typeof window._adminUserSearch === "undefined") window._adminUserSearch = "";
    if (typeof window._adminUserFilter === "undefined") window._adminUserFilter = "전체";
    if (typeof window._adminShowHiddenUsers === "undefined") window._adminShowHiddenUsers = false;
    const cats = (DB.settings && Array.isArray(DB.settings.shiftCategories) && DB.settings.shiftCategories.length)
      ? DB.settings.shiftCategories : ["오픈", "미들", "야간"];
    const filterItems = ["전체", ...cats, "관리자"];
    const matchFn = u => {
      if (!matchesWorkerSearch(u.name, window._adminUserSearch)) return false;
      if (window._adminUserFilter === "관리자") return u.role === "admin";
      if (window._adminUserFilter !== "전체") return u.role !== "admin" && u.defaultShift === window._adminUserFilter;
      return true;
    };
    const activeUsers = DB.users.filter(u => u.active && matchFn(u));
    const hiddenUsers = DB.users.filter(u => !u.active && matchFn(u));
    const renderUserRow = u => `
      <div class="list-item">
        <div style="flex:1;">
          <strong>${esc(u.name)}</strong>
          <span class="badge" style="background:${u.role === 'admin' ? 'var(--primary)' : '#6B7280'};">${u.role === 'admin' ? '관리자' : esc(u.defaultShift)}</span>
          ${u.id === 'u_admin' && String(u.pin) === '0000' ? '<span class="badge badge-danger">초기PIN 변경권장</span>' : ''}
          <div style="font-size:12.5px;color:var(--muted);margin-top:3px;">현재 PIN: <strong>${esc(u.pin)}</strong> ${u.active ? '' : '· <span style="color:var(--danger);">[퇴사/숨김됨]</span>'}</div>
        </div>
        <div style="display:flex;gap:5px;flex-wrap:wrap;justify-content:flex-end;">
          <button class="btn-xs primary" onclick="openUserEditor('${esc(u.id)}')">✏️ 수정/PIN변경</button>
          ${u.id !== 'u_admin' ? `<button class="btn-xs" onclick="toggleUserActive('${esc(u.id)}')">${u.active ? '숨김' : '복구'}</button><button class="btn-xs danger" onclick="deleteUserPermanently('${esc(u.id)}')">🗑️ 삭제</button>` : ''}
        </div>
      </div>
    `;
    box.innerHTML = `
      <div class="card" style="background:#F0FDF4;border-color:#86EFAC;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
          <div>
            <strong>🔐 관리자 비밀번호 &amp; 근무자 관리</strong>
            <div style="font-size:12.5px;color:#166534;margin-top:2px;">이름·초성 검색과 타임 필터로 근무자를 빠르게 찾고 수정·숨김·삭제할 수 있습니다.</div>
          </div>
          <button class="btn" onclick="openUserEditor(null)">➕ 근무자 추가</button>
        </div>
      </div>
      <div class="card">
        <input id="adminUserSearchInput" class="input" style="margin-bottom:8px;" value="${esc(window._adminUserSearch)}" placeholder="🔍 근무자 이름·초성 검색 (예: ㄱㅂㅅ)" oninput="window._adminUserSearch=this.value;renderAdmin();setTimeout(()=>{const el=document.getElementById('adminUserSearchInput');if(el){el.focus();el.setSelectionRange(el.value.length,el.value.length);}},0);" />
        <div class="wf-filter-bar">
          ${filterItems.map(it => `<button type="button" class="wf-chip ${window._adminUserFilter === it ? 'active' : ''}" onclick="window._adminUserFilter='${esc(it)}';renderAdmin();">${esc(it)}</button>`).join("")}
        </div>
        <h3 style="margin-top:4px;">재직 중 계정 (${activeUsers.length}명)</h3>
        ${activeUsers.length ? activeUsers.map(renderUserRow).join("") : '<p style="color:var(--muted);font-size:13px;">조건에 맞는 재직 중 근무자가 없습니다.</p>'}
        ${hiddenUsers.length ? `
          <div style="margin-top:12px;border-top:1px dashed var(--border);padding-top:10px;">
            <button type="button" class="btn btn-gray" style="width:100%;font-size:13px;padding:8px;" onclick="window._adminShowHiddenUsers=!window._adminShowHiddenUsers;renderAdmin();">
              📦 숨김/퇴사 근무자 (${hiddenUsers.length}명) ${window._adminShowHiddenUsers ? '접기 ▲' : '펼치기 ▼'}
            </button>
            ${window._adminShowHiddenUsers ? `<div style="margin-top:8px;">${hiddenUsers.map(renderUserRow).join("")}</div>` : ''}
          </div>
        ` : ''}
      </div>
    `;''',
        "admin users search & collapse",
    )

    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    patch_build_gradle()
    patch_main_activity()
    patch_index_html()
    print("v1.8.3 WORKER FINDER PATCH COMPLETE!")

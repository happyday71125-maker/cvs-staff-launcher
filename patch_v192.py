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
    s = re.sub(r"versionCode\s+\d+", "versionCode 16", s)
    s = re.sub(r'versionName\s+"[^"]+"', 'versionName "1.9.3"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_main_activity():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'"1\.\d+\.\d+ \(Build \d+\)"', '"1.9.3 (Build 16)"', s)

    if "ui_prefs" not in s:
        s = sub_once(
            s,
            r'loadWithOverviewMode = true',
            '''loadWithOverviewMode = true
            val savedZoom = getSharedPreferences("cvs_ui_prefs", Context.MODE_PRIVATE).getInt("uiScalePct", 100).coerceIn(80, 140)
            textZoom = savedZoom''',
            "MainActivity initial textZoom",
        )

    if "fun setUiTextZoom" not in s:
        s = sub_once(
            s,
            r'@JavascriptInterface\s+fun getAppVersion\(\): String \{',
            '''@JavascriptInterface
        fun setUiTextZoom(zoomPct: Int) {
            val clamped = zoomPct.coerceIn(80, 140)
            getSharedPreferences("cvs_ui_prefs", Context.MODE_PRIVATE)
                .edit()
                .putInt("uiScalePct", clamped)
                .apply()
            runOnUiThread {
                if (::webView.isInitialized) {
                    webView.settings.textZoom = clamped
                }
            }
        }

        @JavascriptInterface
        fun getUiTextZoom(): Int {
            return getSharedPreferences("cvs_ui_prefs", Context.MODE_PRIVATE).getInt("uiScalePct", 100)
        }

        @JavascriptInterface
        fun getAppVersion(): String {''',
            "MainActivity setUiTextZoom bridge",
        )

    open(p, "w", encoding="utf-8").write(s)

def patch_code_gs():
    p = os.path.join(ROOT, "server/Code.gs")
    if not os.path.exists(p):
        return
    s = open(p, encoding="utf-8").read()
    s = re.sub(
        r'Handover:\s*\[[^\]]*\]',
        'Handover: ["id", "createdAt", "author", "type", "targetWorker", "targetDate", "content", "confirmedBy"]',
        s,
    )
    if "DATE_COLS" in s and '"targetDate"' not in s.split("DATE_COLS")[1].split(";")[0]:
        s = s.replace('const DATE_COLS = ["date", "expireDate"];', 'const DATE_COLS = ["date", "expireDate", "targetDate"];')
    if "TEXT_COLS" in s and '"targetDate"' not in s.split("TEXT_COLS")[1].split(";")[0]:
        s = s.replace('const TEXT_COLS = ["pin", "date", "expireDate",', 'const TEXT_COLS = ["pin", "date", "expireDate", "targetDate",')
    open(p, "w", encoding="utf-8").write(s)

def patch_index_html():
    p = os.path.join(ROOT, "app/src/main/assets/www/index.html")
    s = open(p, encoding="utf-8").read()
    if "recIncludeEditHistory" in s:
        return

    s = re.sub(r'Web Preview 1\.\d+\.\d+', 'Web Preview 1.9.3', s)

    s = sub_once(
        s,
        r'@media print \{',
        '''body.hide-edit-history-print .edited-tag, body.hide-edit-history-print .raw-time-sub { display: none; }
  @media print {
    body.hide-edit-history-print .edited-tag, body.hide-edit-history-print .raw-time-sub { display: none !important; }''',
        "print CSS hide edit history",
    )

    s = sub_once(
        s,
        r'<div class="tabs">\s*<button class="tab active" onclick="setRecordMode\(\'monthly\', this\)">월별 전체</button>',
        '''<label class="no-print" style="display:flex;align-items:center;gap:8px;margin:2px 0 10px;font-size:13px;color:var(--text);font-weight:700;background:#F8FAFC;border:1px solid var(--border);border-radius:9px;padding:8px 10px;">
      <input type="checkbox" id="recIncludeEditHistory" style="width:18px;height:18px;" onchange="renderRecords()" />
      <span>📋 PDF/인쇄 및 엑셀(CSV) 내보낼 때 <strong>수정 기록·실제 출퇴근 시각</strong> 포함하기 (체크 해제 시 깔끔한 정산표만 출력)</span>
    </label>
    <div class="tabs">
      <button class="tab active" onclick="setRecordMode('monthly', this)">월별 전체</button>''',
        "records includeEditHistory checkbox",
    )

    s = s.replace(
        '<div style="font-size:10.5px;color:var(--muted);">실제 ',
        '<div class="raw-time-sub" style="font-size:10.5px;color:var(--muted);">실제 ',
    )

    s = sub_once(
        s,
        r'<textarea id="handoverText" rows="3" placeholder="다음 근무자에게 전달할 특이사항을 입력하세요\. \(미확인 시 다음 근무자 로그인 때 브리핑 팝업으로 표시됩니다\)"></textarea>',
        '''<div class="row" style="margin-bottom:8px;">
      <div>
        <label style="margin-top:0;">👤 누구에게 전달할까요?</label>
        <select id="handoverTargetWorker" class="input" style="margin-bottom:0;"></select>
      </div>
      <div>
        <label style="margin-top:0;">📅 전달 날짜 (캘린더 지정)</label>
        <input type="date" id="handoverTargetDate" class="input" style="margin-bottom:0;" />
      </div>
    </div>
    <textarea id="handoverText" rows="3" placeholder="전달할 특이사항을 입력하세요. (지정한 날짜에 해당 대상자가 로그인·출근하면 브리핑 팝업으로 자동 안내됩니다)"></textarea>''',
        "handover targetWorker & targetDate HTML",
    )

    s = sub_once(
        s,
        r'<div id="chatRoomHeader"',
        '''<div id="chatDiagBanner" style="display:none;background:#FEF2F2;border:1px solid #FCA5A5;color:#991B1B;border-radius:10px;padding:8px 10px;font-size:12.5px;margin-bottom:8px;line-height:1.45;"></div>
    <div id="chatRoomHeader"''',
        "chatDiagBanner HTML",
    )

    s = sub_once(
        s,
        r'<h2 class="page-title">☁️ 구글 드라이브 연동</h2>',
        '<h2 class="page-title">⚙️ 일반 설정 · 구글 연동</h2>',
        "screen-sync title",
    )

    s = sub_once(
        s,
        r'<section id="screen-sync" class="screen">.*?<div class="page-header">.*?</div>',
        '''<section id="screen-sync" class="screen">
  <div class="page-header">
    <h2 class="page-title">⚙️ 일반 설정 · 구글 연동</h2>
    <button class="btn btn-gray" onclick="go('home')">홈으로</button>
  </div>
  <div class="card" style="border:1.5px solid #86EFAC;background:#F0FDF4;">
    <h3 style="margin-top:0;">🔍 화면 · 글자 크기 조절 (기기 호환성 설정)</h3>
    <p style="font-size:12.5px;color:#166534;margin:0 0 10px;">
      매장 태블릿이나 스마트폰 화면 크기에 맞춰 버튼과 글자 배율을 조절할 수 있습니다. (근무자·관리자 모두 바로 변경 가능)
    </p>
    <div style="display:grid;grid-template-columns:repeat(5, 1fr);gap:5px;margin-bottom:8px;">
      <button type="button" class="wf-chip ui-scale-btn" data-scale="85" onclick="applyAndSaveUiScale(85)">작게<br>85%</button>
      <button type="button" class="wf-chip ui-scale-btn" data-scale="92" onclick="applyAndSaveUiScale(92)">약간작게<br>92%</button>
      <button type="button" class="wf-chip ui-scale-btn" data-scale="100" onclick="applyAndSaveUiScale(100)">기본<br>100%</button>
      <button type="button" class="wf-chip ui-scale-btn" data-scale="110" onclick="applyAndSaveUiScale(110)">크게<br>110%</button>
      <button type="button" class="wf-chip ui-scale-btn" data-scale="120" onclick="applyAndSaveUiScale(120)">아주크게<br>120%</button>
    </div>
    <div style="display:flex;align-items:center;gap:10px;">
      <input type="range" id="uiScaleSlider" min="85" max="125" step="1" value="100" style="flex:1;" oninput="applyAndSaveUiScale(Number(this.value))" />
      <strong id="uiScaleValueLabel" style="min-width:46px;text-align:right;color:var(--primary);">100%</strong>
    </div>
  </div>''',
        "UI scale card in screen-sync",
    )

    s = sub_once(
        s,
        r'<button class="dock-btn" id="dock-cash" onclick="go\(\'cash\'\)">\s*<span class="dock-ico">💰</span><span>시재점검</span>\s*</button>',
        '''<button class="dock-btn" id="dock-cash" onclick="go('cash')">
    <span class="dock-ico">💰</span><span>시재점검</span>
  </button>
  <button class="dock-btn" id="dock-sync" onclick="go('sync')">
    <span class="dock-ico">⚙️</span><span>설정</span>
  </button>''',
        "dock-sync button",
    )

    s = sub_once(
        s,
        r'if \(\(screenName === "apps" \|\| screenName === "admin"\) && !isAdmin\(\)\) \{',
        'if ((screenName === "apps" || screenName === "admin" || screenName === "attendance") && !isAdmin()) {',
        "go() attendance admin guard",
    )

    s = sub_once(
        s,
        r'document\.getElementById\("dock-apps"\)\.style\.display = admin \? "flex" : "none";',
        '''document.getElementById("dock-apps").style.display = admin ? "flex" : "none";
  const dockAtt = document.getElementById("dock-attendance");
  if (dockAtt) dockAtt.style.display = admin ? "flex" : "none";''',
        "refreshAdminVisibility hide dock-attendance for staff",
    )

    s = sub_once(
        s,
        r'adminAttAlertEnabled:\s*true',
        'adminAttAlertEnabled: true,\n    uiScalePct: 100',
        "DEFAULT_DB.settings uiScalePct",
    )

    s = sub_once(
        s,
        r'function checkUnreadHandoverBriefing\(\)\s*\{.*?function confirmAllBriefing\(\)\s*\{.*?\n\}',
        '''function isHandoverRelevantForCurrentUser(h, checkDateNow) {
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
}

function formatHandoverTargetBadge(h) {
  const target = String(h.targetWorker || "ALL").trim();
  const tDate = String(h.targetDate || "").trim();
  const whoTxt = (!target || target === "ALL") ? "전체공통" : `👉 ${target}`;
  const dateTxt = tDate ? ` · 📅 ${tDate}` : "";
  const isSpecific = target && target !== "ALL";
  return `<span class="badge" style="background:${isSpecific ? '#7C3AED' : '#475569'};">${esc(whoTxt + dateTxt)}</span>`;
}

function checkUnreadHandoverBriefing() {
  if (!currentUser) return;
  const unread = (DB.handover || []).filter(h => !h.confirmedBy && isHandoverRelevantForCurrentUser(h, true));
  if (!unread.length) return;
  document.getElementById("briefingList").innerHTML = unread.map(h => `
    <div style="padding:10px 4px;border-bottom:1px solid var(--border);">
      <span class="badge" style="background:${h.type === '소모품부족' ? 'var(--danger)' : 'var(--primary)'};">${esc(h.type)}</span>
      ${formatHandoverTargetBadge(h)}
      <span style="font-size:12px;color:var(--muted);">${esc(h.createdAt)} · ${esc(h.author)}</span>
      <div style="font-size:14.5px;font-weight:700;margin-top:5px;line-height:1.45;">${esc(h.content)}</div>
    </div>
  `).join("");
  document.getElementById("briefingModal").classList.add("open");
}

function confirmAllBriefing() {
  if (!currentUser) return;
  const stamp = currentUser.name + " (" + nowTimeStr() + ")";
  (DB.handover || []).forEach(h => {
    if (!h.confirmedBy && isHandoverRelevantForCurrentUser(h, true)) h.confirmedBy = stamp;
  });
  saveDB();
  syncTableToGoogle("Handover", DB.handover).catch(() => {});
  document.getElementById("briefingModal").classList.remove("open");
  updateHomeBadges();
  if (currentScreen === "handover") renderHandover();
  notify("전달사항 숙지 확인이 기록되었습니다.");
}''',
        "handover briefing filter",
    )

    s = sub_once(
        s,
        r'const unconfirmed = DB\.handover\.filter\(h => !h\.confirmedBy\)\.length;',
        'const unconfirmed = (DB.handover || []).filter(h => !h.confirmedBy && (typeof isHandoverRelevantForCurrentUser !== "function" || isHandoverRelevantForCurrentUser(h, true))).length;',
        "badgeHandover relevant count",
    )

    s = sub_once(
        s,
        r'<td><strong>\$\{esc\(r\.workerName\)\}</strong>\$\{r\.editedInfo \? `<div class="edited-tag">✏️ \$\{esc\(r\.editedInfo\)\}</div>` : ""\}</td>',
        '<td><strong>${esc(r.workerName)}</strong>${(document.getElementById("recIncludeEditHistory") && document.getElementById("recIncludeEditHistory").checked && r.editedInfo) ? `<div class="edited-tag">✏️ ${esc(r.editedInfo)}</div>` : ""}</td>',
        "renderRecords conditional editedInfo",
    )

    s = sub_once(
        s,
        r'function printRecords\(\)\s*\{.*?\n\}',
        '''function printRecords() {
  const inc = Boolean((document.getElementById("recIncludeEditHistory") || {}).checked);
  document.body.classList.toggle("hide-edit-history-print", !inc);
  renderRecords();
  const month = document.getElementById("recMonth").value;
  if (window.AndroidBridge && window.AndroidBridge.printPage) {
    window.AndroidBridge.printPage("편의점_근무기록_" + month);
  } else {
    window.print();
  }
}''',
        "printRecords toggle edit history",
    )

    s = sub_once(
        s,
        r'function exportRecordsCsv\(\)\s*\{.*?\n\}',
        '''function exportRecordsCsv() {
  const month = document.getElementById("recMonth").value || todayStr().slice(0, 7);
  const adminFlag = isAdmin();
  const worker = (!adminFlag && currentUser) ? currentUser.name : document.getElementById("recWorkerFilter").value;
  const incHistory = Boolean((document.getElementById("recIncludeEditHistory") || {}).checked);
  let rows = DB.attendance.filter(a => String(a.date || "").startsWith(month));
  if (worker !== "ALL") rows = rows.filter(a => a.workerName === worker);
  const csvEsc = v => '"' + String(v == null ? "" : v).replace(/"/g, '""') + '"';
  const header = incHistory
    ? ["날짜", "요일", "근무자", "구분", "대타대상", "인정출근", "인정퇴근", "실제출근", "실제퇴근", "인정시간(h)", "비고", "수정이력"]
    : ["날짜", "요일", "근무자", "구분", "대타대상", "출근(인정)", "퇴근(인정)", "근무시간(h)", "비고"];
  const lines = [header.map(csvEsc).join(",")];
  rows.forEach(r => {
    const cols = incHistory
      ? [r.date, r.dayOfWeek, r.workerName, r.type, r.subTarget || "", r.clockIn, r.clockOut || "근무중", r.rawClockIn || "", r.rawClockOut || "", r.hours || 0, r.note || "", r.editedInfo || ""]
      : [r.date, r.dayOfWeek, r.workerName, r.type, r.subTarget || "", r.clockIn, r.clockOut || "근무중", r.hours || 0, r.note || ""];
    lines.push(cols.map(csvEsc).join(","));
  });
  const csvStr = lines.join("\\r\\n");
  const fileName = `근무기록_${month}${worker !== "ALL" ? "_" + worker : ""}.csv`;
  if (window.AndroidBridge && window.AndroidBridge.saveCsvFile) {
    const saved = window.AndroidBridge.saveCsvFile(fileName, csvStr);
    if (saved) return notify(`엑셀(CSV) 저장 완료: ${saved}`);
  }
  const blob = new Blob(["\\uFEFF" + csvStr], { type: "text/csv;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = fileName;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  notify(`CSV 파일(${fileName}) 다운로드 완료`);
}''',
        "exportRecordsCsv conditional history",
    )

    s = sub_once(
        s,
        r'function reportConsumable\(itemName\)\s*\{.*?function renderHandover\(\)\s*\{.*?\n\}',
        '''function populateHandoverFormDefaults() {
  const sel = document.getElementById("handoverTargetWorker");
  if (sel) {
    const curVal = sel.value || "ALL";
    const staffOpts = (DB.users || []).filter(u => u.active && u.role !== "admin")
      .map(u => `<option value="${esc(u.name)}">👤 ${esc(u.name)} (${esc(u.defaultShift || "근무자")})</option>`).join("");
    sel.innerHTML = `<option value="ALL">📢 전체 근무자 공통</option><option value="관리자">👑 점주(관리자)에게만</option>` + staffOpts;
    if ([...sel.options].some(o => o.value === curVal)) sel.value = curVal;
  }
  const dt = document.getElementById("handoverTargetDate");
  if (dt && !dt.value) dt.value = todayStr();
}

function reportConsumable(itemName) {
  if (!currentUser) return openLoginModal();
  const rec = {
    id: "h_" + Date.now(),
    createdAt: new Date().toLocaleString("ko-KR"),
    author: currentUser.name,
    type: "소모품부족",
    targetWorker: "관리자",
    targetDate: todayStr(),
    content: `[부족 신고] ${itemName} 재고가 부족합니다. 발주 확인 부탁드립니다.`,
    confirmedBy: ""
  };
  DB.handover.unshift(rec);
  saveDB();
  pushSingleRow("Handover", rec);
  updateHomeBadges();
  renderHandover();
  notify(itemName + " 부족 신고 완료 (관리자 전달)");
}

function addHandover() {
  if (!currentUser) return openLoginModal();
  const txt = document.getElementById("handoverText").value.trim();
  if (!txt) return notify("내용을 입력해 주세요.");
  const targetWorker = (document.getElementById("handoverTargetWorker") || {}).value || "ALL";
  const targetDate = (document.getElementById("handoverTargetDate") || {}).value || todayStr();
  const rec = {
    id: "h_" + Date.now(),
    createdAt: new Date().toLocaleString("ko-KR"),
    author: currentUser.name,
    type: isAdmin() ? "관리자공지" : "인수인계",
    targetWorker,
    targetDate,
    content: txt,
    confirmedBy: ""
  };
  DB.handover.unshift(rec);
  document.getElementById("handoverText").value = "";
  saveDB();
  pushSingleRow("Handover", rec);
  updateHomeBadges();
  renderHandover();
  const whoLabel = targetWorker === "ALL" ? "전체" : targetWorker;
  notify(`전달사항 등록 완료 (${targetDate} · ${whoLabel})`);
}

function confirmHandover(id) {
  if (!currentUser) return openLoginModal();
  const item = DB.handover.find(h => h.id === id);
  if (item) {
    item.confirmedBy = currentUser.name + " (" + nowTimeStr() + ")";
    saveDB();
    syncTableToGoogle("Handover", DB.handover).catch(() => {});
    updateHomeBadges();
    renderHandover();
  }
}

function openHandoverEditor(id) {
  if (!isAdmin()) return;
  const item = DB.handover.find(h => h.id === id);
  if (!item) return;
  const curTarget = item.targetWorker || "ALL";
  const curDate = item.targetDate || todayStr();
  const staffOpts = (DB.users || []).filter(u => u.active && u.role !== "admin")
    .map(u => `<option value="${esc(u.name)}" ${curTarget === u.name ? "selected" : ""}>👤 ${esc(u.name)}</option>`).join("");
  openEditorModal("전달사항 수정", `
    <div class="row">
      <div>
        <label>전달 대상</label>
        <select id="edHoTarget" class="input">
          <option value="ALL" ${curTarget === "ALL" ? "selected" : ""}>📢 전체 공통</option>
          <option value="관리자" ${curTarget === "관리자" ? "selected" : ""}>👑 관리자</option>
          ${staffOpts}
        </select>
      </div>
      <div>
        <label>전달 날짜</label>
        <input type="date" id="edHoDate" class="input" value="${esc(curDate)}" />
      </div>
    </div>
    <label>내용</label>
    <textarea id="edHoContent" rows="4">${esc(item.content)}</textarea>
    <label style="display:flex;align-items:center;gap:8px;">
      <input type="checkbox" id="edHoResetConfirm" /> 미확인 상태로 되돌리기 (대상자에게 브리핑 다시 띄움)
    </label>
  `, function() {
    const c = document.getElementById("edHoContent").value.trim();
    if (!c) return notify("내용을 입력해 주세요.");
    item.targetWorker = document.getElementById("edHoTarget").value || "ALL";
    item.targetDate = document.getElementById("edHoDate").value || "";
    item.content = c;
    if (document.getElementById("edHoResetConfirm").checked) item.confirmedBy = "";
    saveDB();
    syncTableToGoogle("Handover", DB.handover).catch(() => {});
    closeEditorModal();
    updateHomeBadges();
    renderHandover();
    notify("전달사항이 수정되었습니다.");
  });
}

function deleteHandover(id) {
  if (!isAdmin()) return;
  DB.handover = DB.handover.filter(h => h.id !== id);
  saveDB();
  syncTableToGoogle("Handover", DB.handover).catch(() => {});
  updateHomeBadges();
  renderHandover();
}

function renderHandover() {
  populateHandoverFormDefaults();
  const admin = isAdmin();
  const visibleItems = (DB.handover || []).filter(h => admin || isHandoverRelevantForCurrentUser(h, false) || (currentUser && h.author === currentUser.name));
  document.getElementById("handoverList").innerHTML = visibleItems.map(h => `
    <div class="list-item">
      <div style="flex:1;">
        <div style="display:flex;gap:4px;flex-wrap:wrap;align-items:center;">
          <span class="badge" style="background:${h.type === '소모품부족' || h.type === '시재차액' ? 'var(--danger)' : (h.type === '관리자공지' ? 'var(--accent)' : 'var(--primary)')};">${esc(h.type)}</span>
          ${formatHandoverTargetBadge(h)}
          <span style="font-size:12px;color:var(--muted);">${esc(h.createdAt)} · 작성: ${esc(h.author)}</span>
        </div>
        <div style="margin-top:6px;font-size:15px;">${esc(h.content)}</div>
        ${h.confirmedBy ? `<div style="font-size:12px;color:var(--primary-light);margin-top:4px;">✅ 확인: ${esc(h.confirmedBy)}</div>` : ''}
      </div>
      <div style="display:flex;gap:4px;align-items:center;">
        ${!h.confirmedBy ? `<button class="btn-xs primary" onclick="confirmHandover('${esc(h.id)}')">확인</button>` : ''}
        ${admin ? `
          <button class="btn-xs" onclick="openHandoverEditor('${esc(h.id)}')">✏️</button>
          <button class="btn-xs danger" onclick="deleteHandover('${esc(h.id)}')">🗑️</button>
        ` : ''}
      </div>
    </div>
  `).join("") || "<p style='color:var(--muted);'>표시할 전달사항이 없습니다.</p>";
}''',
        "handover targetWorker & targetDate JS",
    )

    s = sub_once(
        s,
        r'return protectedUris;\s*\}',
        '''  (DB.expiryItems || []).forEach(x => {
    if (x.photoUrl && String(x.photoUrl).startsWith("file:")) protectedUris.push(x.photoUrl);
  });
  (DB.chatMessages || []).forEach(m => {
    if (m.photoUrl && String(m.photoUrl).startsWith("file:")) protectedUris.push(m.photoUrl);
  });
  return protectedUris;
}''',
        "protect expiry & chat local photos",
    )

    s = sub_once(
        s,
        r'function renderSyncScreen\(\)\s*\{\s*const st = DB\.settings \|\| DEFAULT_DB\.settings;',
        '''function applyUiScaleToView(pct) {
  const clamped = Math.max(85, Math.min(125, Number(pct) || 100));
  if (window.AndroidBridge && window.AndroidBridge.setUiTextZoom) {
    try { window.AndroidBridge.setUiTextZoom(clamped); } catch (e) {}
    document.documentElement.style.zoom = "";
  } else {
    document.documentElement.style.zoom = (clamped / 100).toFixed(2);
  }
  const lbl = document.getElementById("uiScaleValueLabel");
  if (lbl) lbl.textContent = clamped + "%";
  const slider = document.getElementById("uiScaleSlider");
  if (slider && Number(slider.value) !== clamped) slider.value = String(clamped);
  document.querySelectorAll(".ui-scale-btn").forEach(btn => {
    btn.classList.toggle("active", Number(btn.dataset.scale) === clamped);
  });
}

function applyAndSaveUiScale(pct) {
  const clamped = Math.max(85, Math.min(125, Number(pct) || 100));
  DB.settings.uiScalePct = clamped;
  saveDB();
  applyUiScaleToView(clamped);
}

function renderSyncScreen() {
  const st = DB.settings || DEFAULT_DB.settings;
  applyUiScaleToView(st.uiScalePct || 100);''',
        "UI scale functions & renderSyncScreen",
    )

    s = sub_once(
        s,
        r'async function pushSingleRow\(sheet, data\)\s*\{.*?\n\}',
        '''async function pushSingleRow(sheet, data) {
  if (!DB.gasUrl) return { ok: false, reason: "no_url" };
  try {
    const res = await fetch(DB.gasUrl, {
      method: "POST",
      headers: { "Content-Type": "text/plain;charset=utf-8" },
      body: JSON.stringify({ action: "appendRow", sheet, data })
    });
    const json = await res.json();
    if (json && json.status === "ok") return { ok: true };
    return { ok: false, reason: (json && json.message) ? json.message : "unknown_sheet_or_old_script" };
  } catch (e) {
    return { ok: false, reason: String(e) };
  }
}''',
        "pushSingleRow status return",
    )

    s = sub_once(
        s,
        r'await pushSingleRow\("Chat_Messages", msg\);\s*setTimeout\(\(\) => pollChatFromGoogle\(true\), 1200\);',
        '''const pushRes = await pushSingleRow("Chat_Messages", msg);
  const diag = document.getElementById("chatDiagBanner");
  if (!DB.gasUrl) {
    if (diag) {
      diag.style.display = "block";
      diag.innerHTML = "⚠️ <strong>구글 연동 URL이 아직 설정되지 않았습니다.</strong> 하단 [⚙️ 설정]에서 Apps Script 웹 앱 URL을 저장해야 다른 기기와 대화가 오갑니다.";
    }
  } else if (!pushRes.ok) {
    if (diag) {
      diag.style.display = "block";
      diag.innerHTML = "⚠️ <strong>구글 시트에 톡방(Chat_Messages) 전송 실패!</strong> Apps Script에 최신 <code>Code.gs</code>를 붙여넣고 <strong>[배포 → 배포 관리 → 수정(✏️) → 새 버전 → 배포]</strong>를 꼭 진행해 주세요.";
    }
    notify("전송 실패: Apps Script 최신 코드 배포가 필요합니다.");
  } else if (diag) {
    diag.style.display = "none";
  }
  setTimeout(() => pollChatFromGoogle(true), 1200);''',
        "sendChatMessage diagnostic check",
    )

    s = sub_once(
        s,
        r'async function pollChatFromGoogle\(silent\)\s*\{.*?\n\}',
        '''async function pollChatFromGoogle(silent) {
  const diag = document.getElementById("chatDiagBanner");
  if (!DB.gasUrl) {
    if (diag && currentScreen === "chat") {
      diag.style.display = "block";
      diag.innerHTML = "⚠️ <strong>구글 연동 URL 미등록:</strong> 하단 [⚙️ 설정]에서 Apps Script URL을 먼저 등록해 주세요.";
    }
    if (!silent) notify("먼저 구글 연동 URL을 등록해 주세요.");
    return;
  }
  try {
    const sep = DB.gasUrl.indexOf("?") > -1 ? "&" : "?";
    const res = await fetch(DB.gasUrl + sep + "action=getChat&_t=" + Date.now());
    const json = await res.json();
    if (json.status === "ok" && Array.isArray(json.Chat_Messages)) {
      if (diag) diag.style.display = "none";
      const mergedMap = {};
      json.Chat_Messages.forEach(m => { if (m.id) mergedMap[m.id] = m; });
      (DB.chatMessages || []).forEach(m => {
        if (m.id && !mergedMap[m.id] && Date.now() - Number(m.timestampMs || 0) < 30000) {
          mergedMap[m.id] = m;
        }
      });
      DB.chatMessages = Object.values(mergedMap);
      pruneLocalChatMessages();
      saveDB();
      if (currentScreen === "chat") {
        markChatAsRead();
        renderChatMessages();
      } else {
        updateChatBadge();
      }
      if (!silent) notify("최신 대화를 불러왔습니다.");
    } else if (json.status === "ok" && !Array.isArray(json.Chat_Messages)) {
      if (diag && currentScreen === "chat") {
        diag.style.display = "block";
        diag.innerHTML = "🚨 <strong>구버전 Apps Script 감지됨:</strong> 현재 구글 시트의 Apps Script에 <code>Chat_Messages</code> 톡방 기능이 없습니다. 안내드린 최신 <code>Code.gs</code> 전체를 덮어쓰고 <strong>[배포 관리 → 수정(✏️) → 새 버전 → 배포]</strong>해 주세요!";
      }
      if (!silent) notify("Apps Script 구버전 감지: 새 버전 배포가 필요합니다.");
    }
  } catch (e) {
    if (diag && currentScreen === "chat") {
      diag.style.display = "block";
      diag.innerHTML = "❌ <strong>톡방 서버 연결 실패:</strong> 인터넷 연결 또는 Apps Script 배포 권한(액세스 권한: <strong>모든 사용자</strong>)을 확인해 주세요.";
    }
    if (!silent) notify("대화 불러오기 실패: 네트워크 또는 Code.gs 배포를 확인해 주세요.");
  }
}''',
        "pollChatFromGoogle diagnostics",
    )

    s = sub_once(
        s,
        r'time:\s*String\(t\.time \|\| "09:00"\),\s*title:\s*String\(t\.title \|\| ""\),',
        'time: t.time !== undefined && t.time !== null ? String(t.time).trim() : "",\n        title: String(t.title || ""),\n        order: Number(t.order || 0),',
        "pullAllFromGoogle preserve empty time & order",
    )

    s = sub_once(
        s,
        r'updateClockAndAlarm\(\);\s*refreshAdminVisibility\(\);',
        '''if (typeof applyUiScaleToView === "function") {
  applyUiScaleToView((DB.settings && DB.settings.uiScalePct) ? DB.settings.uiScalePct : 100);
}
updateClockAndAlarm();
refreshAdminVisibility();''',
        "boot applyUiScaleToView",
    )

    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    patch_build_gradle()
    patch_main_activity()
    patch_code_gs()
    patch_index_html()
    print("v1.9.2 FULL PATCH & AUDIT COMPLETE!")

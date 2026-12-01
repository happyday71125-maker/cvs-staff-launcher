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
    s = re.sub(r"versionCode\s+\d+", "versionCode 14", s)
    s = re.sub(r'versionName\s+"[^"]+"', 'versionName "1.9.1"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_main_activity():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'"1\.\d+\.\d+ \(Build \d+\)"', '"1.9.1 (Build 14)"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_code_gs():
    p = os.path.join(ROOT, "server/Code.gs")
    if not os.path.exists(p):
        return
    s = open(p, encoding="utf-8").read()
    s = re.sub(
        r'Tasks:\s*\[[^\]]*\]',
        'Tasks: ["id", "shift", "time", "title", "requirePhoto", "alarmEnabled", "ttsEnabled", "ttsText", "order"]',
        s,
    )
    s = re.sub(
        r'Expiry_Logs:\s*\[[^\]]*\]',
        'Expiry_Logs: ["id", "productName", "category", "expireDate", "expireTime", "memo", "photoUrl", "createdBy", "createdAt", "tts30", "tts10", "done", "doneBy", "doneAt"]',
        s,
    )
    open(p, "w", encoding="utf-8").write(s)

def patch_index_html():
    p = os.path.join(ROOT, "app/src/main/assets/www/index.html")
    s = open(p, encoding="utf-8").read()
    if "moveTaskOrder" in s:
        return

    s = re.sub(r'Web Preview 1\.\d+\.\d+', 'Web Preview 1.9.1', s)

    s = sub_once(
        s,
        r'<button class="btn" style="width:100%;" onclick="addExpiryItem\(\)">폐기 예정 등록</button>',
        '''<div style="margin:6px 0 10px;">
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn btn-outline" style="padding:8px 12px;font-size:13px;" onclick="triggerExpiryPhotoPicker()">📷 사진 추가 (선택)</button>
        <span id="expPhotoHint" style="font-size:12px;color:var(--muted);">상품·유통기한 사진을 함께 남길 수 있습니다.</span>
      </div>
      <input type="file" id="expPhotoInput" accept="image/*" style="display:none;" onchange="handleExpiryPhotoSelected(event)" />
      <div id="expPhotoPreviewBar" class="chat-photo-preview-bar" style="margin-top:8px;margin-bottom:0;">
        <img id="expPhotoPreviewImg" src="" alt="폐기 사진 미리보기" />
        <div style="flex:1;font-size:12.5px;color:#334155;font-weight:700;">사진 첨부 준비됨</div>
        <button type="button" class="btn-xs danger" onclick="clearPendingExpiryPhoto()">✕ 삭제</button>
      </div>
    </div>
    <button class="btn" style="width:100%;" onclick="addExpiryItem()">폐기 예정 등록</button>''',
        "screen-expiry photo HTML",
    )

    s = sub_once(
        s,
        r'const doneCount = DB\.tasks\.filter\(t => Boolean\(findTodayTaskLog\(today, t\)\)\)\.length;\s*const remainTasks = Math\.max\(0, DB\.tasks\.length - doneCount\);',
        '''const scopedTasks = (!isAdmin() && currentUser)
    ? DB.tasks.filter(t => t.shift === (currentUser.defaultShift || "오픈") || t.shift === "공통")
    : DB.tasks;
  const doneCount = scopedTasks.filter(t => Boolean(findTodayTaskLog(today, t))).length;
  const remainTasks = Math.max(0, scopedTasks.length - doneCount);''',
        "badgeTasks staff scope",
    )

    s = sub_once(
        s,
        r'\.\.\.DB\.tasks\.filter\(t => t\.alarmEnabled !== false\)\.map\(t => \(\{ time: t\.time, title: `\[\$\{t\.shift\}\] \$\{t\.title\}` \}\)\),',
        '...DB.tasks.filter(t => t.alarmEnabled !== false && String(t.time || "").trim()).map(t => ({ time: t.time, title: `[${t.shift}] ${t.title}` })),',
        "updateClockAndAlarm skip no-time tasks",
    )

    s = sub_once(
        s,
        r'  const subStrip = document\.getElementById\("staffSubStrip"\);\s*if \(subStrip\) \{\s*subStrip\.style\.display = isStaff \? "flex" : "none";\s*\}',
        '  const subStrip = document.getElementById("staffSubStrip");\n  if (subStrip) subStrip.style.display = "none";',
        "hide staffSubStrip",
    )

    s = sub_once(
        s,
        r'const STAFF_CORE_TILE_ORDER = \[[^\]]*\];',
        'const STAFF_CORE_TILE_ORDER = ["checklist", "shelves", "expiry", "handover", "cash", "rules", "chat", "records"];',
        "STAFF_CORE_TILE_ORDER 8 tiles",
    )

    s = sub_once(
        s,
        r'const items = DB\.tasks\.filter\(t => currentShiftFilter === "전체" \|\| t\.shift === currentShiftFilter \|\| t\.shift === "공통"\)\.slice\(\)\.sort\(\(a, b\) => String\(a\.time \|\| ""\)\.localeCompare\(String\(b\.time \|\| ""\)\)\);',
        'const items = DB.tasks.filter(t => currentShiftFilter === "전체" || t.shift === currentShiftFilter || t.shift === "공통");',
        "renderChecklist keep order",
    )

    s = sub_once(
        s,
        r'<span class="badge" style="background:\$\{t\.shift === \'공통\' \? \'var\(--info\)\' : \'var\(--primary\)\'\};">\$\{esc\(t\.shift\)\} \$\{esc\(t\.time\)\}</span>',
        '<span class="badge" style="background:${t.shift === \'공통\' ? \'var(--info)\' : \'var(--primary)\'};">${esc(t.shift)} ${esc(t.time || "상시")}</span>',
        "renderChecklist time badge",
    )

    s = sub_once(
        s,
        r'\$\{t\.alarmEnabled !== false && t\.ttsEnabled !== false \? \'<span class="badge badge-info">🔊 TTS</span>\' : \'\'\}',
        '${t.time && t.alarmEnabled !== false && t.ttsEnabled !== false ? \'<span class="badge badge-info">🔊 TTS</span>\' : \'\'}',
        "renderChecklist TTS badge guard",
    )

    s = sub_once(
        s,
        r'<button class="btn-xs" onclick="openTaskEditor\(\$\{Number\(t\.id\)\}\)">✏️ 수정</button>\s*<button class="btn-xs danger" onclick="deleteTask\(\$\{Number\(t\.id\)\}\)">🗑️</button>',
        '''<button class="btn-xs" onclick="moveTaskOrder(${Number(t.id)}, -1)" title="위로">▲</button>
                <button class="btn-xs" onclick="moveTaskOrder(${Number(t.id)}, 1)" title="아래로">▼</button>
                <button class="btn-xs" onclick="openTaskEditor(${Number(t.id)})">✏️ 수정</button>
                <button class="btn-xs danger" onclick="deleteTask(${Number(t.id)})">🗑️</button>''',
        "renderChecklist reorder buttons",
    )

    s = sub_once(
        s,
        r'function openTaskEditor\(taskId\)\s*\{.*?updateHomeBadges\(\);',
        '''function moveTaskOrder(taskId, delta) {
  if (!isAdmin()) return;
  const idx = DB.tasks.findIndex(t => Number(t.id) === Number(taskId));
  if (idx < 0) return;
  const target = idx + delta;
  if (target < 0 || target >= DB.tasks.length) return;
  const tmp = DB.tasks[idx];
  DB.tasks[idx] = DB.tasks[target];
  DB.tasks[target] = tmp;
  DB.tasks.forEach((t, i) => { t.order = i + 1; });
  saveDB();
  syncTableToGoogle("Tasks", DB.tasks).catch(() => {});
  if (currentScreen === "checklist") renderChecklist();
  if (currentScreen === "admin") renderAdmin();
}

function toggleTaskNoTimeField(checked) {
  const timeEl = document.getElementById("edTaskTime");
  const alarmEl = document.getElementById("edTaskAlarm");
  if (timeEl) {
    timeEl.disabled = checked;
    if (checked) timeEl.value = "";
    else if (!timeEl.value) timeEl.value = "14:00";
  }
  if (alarmEl && checked) alarmEl.checked = false;
}

function openTaskEditor(taskId) {
  if (!isAdmin()) return;
  const existing = taskId != null ? DB.tasks.find(t => Number(t.id) === Number(taskId)) : null;
  const shiftVal = existing ? existing.shift : (currentShiftFilter !== "전체" ? currentShiftFilter : "공통");
  const hasTime = existing ? Boolean(String(existing.time || "").trim()) : true;
  const timeVal = existing ? (existing.time || "") : "14:00";
  const titleVal = existing ? existing.title : "";
  const reqPhoto = existing ? Boolean(existing.requirePhoto) : true;
  const alarmOn = existing ? (hasTime && existing.alarmEnabled !== false) : true;
  const ttsOn = existing ? existing.ttsEnabled !== false : true;
  const ttsTxt = existing ? (existing.ttsText || "") : "";

  const html = `
    <div class="row">
      <div>
        <label>근무 구분</label>
        <select id="edTaskShift">
          ${getAllShiftOptionsWithCommon().map(sh => `<option value="${esc(sh)}" ${shiftVal === sh ? "selected" : ""}>${esc(sh === "공통" ? "공통 (모든 타임에 자동 포함)" : sh)}</option>`).join("")}
        </select>
      </div>
      <div>
        <label>알람 시각 (선택)</label>
        <input type="time" id="edTaskTime" class="input" value="${esc(timeVal)}" ${hasTime ? "" : "disabled"} />
      </div>
    </div>
    <label style="display:flex;align-items:center;gap:8px;margin-bottom:8px;font-size:13.5px;color:#0F766E;font-weight:700;">
      <input type="checkbox" id="edTaskNoTime" ${hasTime ? "" : "checked"} onchange="toggleTaskNoTimeField(this.checked)" /> ⏰ 시간 미지정 (상시/수시 업무로 등록)
    </label>
    <label>업무명</label>
    <input id="edTaskTitle" class="input" value="${esc(titleVal)}" placeholder="예: 유통기한 폐기 점검" />
    <label style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
      <input type="checkbox" id="edTaskPhoto" ${reqPhoto ? "checked" : ""} /> 📸 사진 촬영 인증 필수
    </label>
    <label style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
      <input type="checkbox" id="edTaskAlarm" ${alarmOn ? "checked" : ""} /> 🔔 정시 알람 활성화 (시간 지정 시)
    </label>
    <label style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
      <input type="checkbox" id="edTaskTts" ${ttsOn ? "checked" : ""} /> 🔊 알람 시 TTS 음성으로 읽어주기
    </label>
    <label>커스텀 TTS 안내 문구 (비우면 업무명 자동 읽기)</label>
    <input id="edTaskTtsText" class="input" value="${esc(ttsTxt)}" placeholder="예: 지금은 폐기 상품을 스캔하고 사진을 찍어주세요." />
  `;
  openEditorModal(existing ? "업무 및 알람 수정" : "새 업무 추가", html, function() {
    const title = document.getElementById("edTaskTitle").value.trim();
    if (!title) return notify("업무명을 입력해 주세요.");
    const noTime = Boolean(document.getElementById("edTaskNoTime").checked);
    const rawTime = noTime ? "" : (document.getElementById("edTaskTime").value || "").trim();
    const payload = {
      shift: document.getElementById("edTaskShift").value,
      time: rawTime,
      title,
      requirePhoto: document.getElementById("edTaskPhoto").checked,
      alarmEnabled: Boolean(rawTime) && document.getElementById("edTaskAlarm").checked,
      ttsEnabled: document.getElementById("edTaskTts").checked,
      ttsText: document.getElementById("edTaskTtsText").value.trim()
    };
    if (existing) {
      Object.assign(existing, payload);
    } else {
      DB.tasks.push(Object.assign({ id: (Date.now() % 79999) + 10000, order: DB.tasks.length + 1 }, payload));
    }
    DB.tasks.forEach((t, i) => { t.order = i + 1; });
    saveDB();
    registerNativeAlarms();
    syncTableToGoogle("Tasks", DB.tasks).catch(() => {});
    closeEditorModal();
    updateClockAndAlarm();
    updateHomeBadges();''',
        "openTaskEditor optional time + reorder",
    )

    s = sub_once(
        s,
        r'\$\{DB\.tasks\.map\(t => `\s*<div class="list-item">\s*<div style="flex:1;">\s*<span class="badge" style="background:\$\{t\.shift === \'공통\' \? \'var\(--info\)\' : \'var\(--primary\)\'\};">\$\{esc\(t\.shift\)\} \$\{esc\(t\.time\)\}</span>\s*<strong style="margin-left:4px;">\$\{esc\(t\.title\)\}</strong> \$\{t\.requirePhoto \? \'📸\' : \'\'\} \$\{t\.ttsEnabled !== false \? \'🔊\' : \'\'\}\s*</div>\s*<div style="display:flex;gap:5px;">\s*<button class="btn-xs" onclick="openTaskEditor\(\$\{Number\(t\.id\)\}\)">✏️ 수정</button>\s*<button class="btn-xs danger" onclick="deleteTask\(\$\{Number\(t\.id\)\}\)">🗑️</button>\s*</div>\s*</div>\s*`\)\.join\(""\)\}',
        '''${DB.tasks.map((t, idx) => `
          <div class="list-item">
            <div style="flex:1;">
              <span class="badge" style="background:${t.shift === '공통' ? 'var(--info)' : 'var(--primary)'};">${esc(t.shift)} ${esc(t.time || '상시')}</span>
              <strong style="margin-left:4px;">${esc(t.title)}</strong> ${t.requirePhoto ? '📸' : ''} ${t.time && t.ttsEnabled !== false ? '🔊' : ''}
            </div>
            <div style="display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end;">
              <button class="btn-xs" ${idx === 0 ? 'disabled' : ''} onclick="moveTaskOrder(${Number(t.id)}, -1)">▲</button>
              <button class="btn-xs" ${idx === DB.tasks.length - 1 ? 'disabled' : ''} onclick="moveTaskOrder(${Number(t.id)}, 1)">▼</button>
              <button class="btn-xs" onclick="openTaskEditor(${Number(t.id)})">✏️ 수정</button>
              <button class="btn-xs danger" onclick="deleteTask(${Number(t.id)})">🗑️</button>
            </div>
          </div>
        `).join("")}''',
        "admin tasks reorder buttons",
    )

    s = sub_once(
        s,
        r'function initRecordsScreen\(\)\s*\{.*?renderRecords\(\);\s*\}',
        '''function initRecordsScreen() {
  const m = document.getElementById("recMonth");
  if (!m.value) m.value = todayStr().slice(0, 7);
  const wf = document.getElementById("recWorkerFilter");
  if (isAdmin()) {
    wf.disabled = false;
    wf.innerHTML = `<option value="ALL">전체 근무자</option>` + DB.users.map(u => `<option value="${esc(u.name)}">${esc(u.name)}</option>`).join("");
  } else if (currentUser) {
    wf.disabled = true;
    wf.innerHTML = `<option value="${esc(currentUser.name)}">${esc(currentUser.name)} (본인 기록만 조회)</option>`;
    wf.value = currentUser.name;
  }
  renderRecords();
}''',
        "initRecordsScreen staff self-only",
    )

    s = sub_once(
        s,
        r'function renderRecords\(\)\s*\{\s*const month = document\.getElementById\("recMonth"\)\.value;\s*const worker = document\.getElementById\("recWorkerFilter"\)\.value;\s*let rows = DB\.attendance\.filter\(a => String\(a\.date \|\| ""\)\.startsWith\(month\)\);\s*if \(worker !== "ALL"\) rows = rows\.filter\(a => a\.workerName === worker\);',
        '''function renderRecords() {
  const month = document.getElementById("recMonth").value;
  const adminFlag = isAdmin();
  const wf = document.getElementById("recWorkerFilter");
  const worker = (!adminFlag && currentUser) ? currentUser.name : wf.value;
  if (!adminFlag && currentUser && wf) {
    wf.disabled = true;
    if (wf.value !== currentUser.name) {
      wf.innerHTML = `<option value="${esc(currentUser.name)}">${esc(currentUser.name)} (본인 기록만 조회)</option>`;
      wf.value = currentUser.name;
    }
  }
  let rows = DB.attendance.filter(a => String(a.date || "").startsWith(month));
  if (worker !== "ALL") rows = rows.filter(a => a.workerName === worker);''',
        "renderRecords staff self-only",
    )

    s = sub_once(
        s,
        r'function renderExpiryScreen\(\)\s*\{.*?notify\("폐기 예정 상품이 등록되었습니다\."\);\s*\}',
        '''let pendingExpiryPhotoBase64 = "";

function triggerExpiryPhotoPicker() {
  if (!currentUser) return openLoginModal();
  const inp = document.getElementById("expPhotoInput");
  if (inp) { inp.value = ""; inp.click(); }
}

function handleExpiryPhotoSelected(event) {
  const file = event && event.target && event.target.files ? event.target.files[0] : null;
  if (!file) return;
  compressImageFile(file, 1080, 0.78, function(base64) {
    pendingExpiryPhotoBase64 = base64;
    const bar = document.getElementById("expPhotoPreviewBar");
    const img = document.getElementById("expPhotoPreviewImg");
    if (img) img.src = base64;
    if (bar) bar.style.display = "flex";
  });
}

function clearPendingExpiryPhoto() {
  pendingExpiryPhotoBase64 = "";
  const bar = document.getElementById("expPhotoPreviewBar");
  const img = document.getElementById("expPhotoPreviewImg");
  if (img) img.src = "";
  if (bar) bar.style.display = "none";
}

function renderExpiryScreen() {
  const dateEl = document.getElementById("expDate");
  if (dateEl && !dateEl.value) dateEl.value = todayStr();
  const box = document.getElementById("expiryListBox");
  if (!box) return;
  const admin = isAdmin();
  const today = todayStr();
  const items = (DB.expiryItems || []).slice().sort((a, b) => {
    if (Boolean(a.done) !== Boolean(b.done)) return a.done ? 1 : -1;
    return (`${a.expireDate || ""} ${a.expireTime || ""}`).localeCompare(`${b.expireDate || ""} ${b.expireTime || ""}`);
  });
  if (!items.length) {
    box.innerHTML = "<p style='color:var(--muted);text-align:center;padding:16px;'>등록된 폐기 예정 상품이 없습니다.</p>";
    return;
  }
  box.innerHTML = items.map(item => {
    const dDiff = Math.round((new Date(item.expireDate + "T00:00:00") - new Date(today + "T00:00:00")) / 86400000);
    const dBadge = item.done
      ? '<span class="badge badge-ok">폐기완료</span>'
      : (dDiff < 0 ? `<span class="badge badge-danger">기한경과 D+${Math.abs(dDiff)}</span>`
        : (dDiff === 0 ? '<span class="badge badge-danger">오늘 폐기 D-DAY</span>'
          : `<span class="badge badge-warn">D-${dDiff}</span>`));
    const rawPhoto = item.photoUrl || "";
    const dispPhoto = rawPhoto ? (typeof normalizeDisplayPhotoUrl === "function" ? normalizeDisplayPhotoUrl(rawPhoto) : rawPhoto) : "";
    const photoHtml = dispPhoto
      ? `<div style="margin-top:6px;"><img src="${esc(dispPhoto)}" referrerpolicy="no-referrer" alt="폐기 상품 사진" style="width:120px;height:90px;object-fit:cover;border-radius:8px;border:1px solid var(--border);cursor:pointer;" onclick="openPhotoViewer('${esc(dispPhoto)}', '${esc(item.productName + " · " + item.expireDate + " " + item.expireTime)}')" /></div>`
      : "";
    return `
      <div class="list-item" style="align-items:flex-start;opacity:${item.done ? '0.68' : '1'};">
        <div style="flex:1;">
          ${dBadge}
          <span class="badge">${esc(item.category || "기타")}</span>
          <strong style="margin-left:4px;">${esc(item.productName)}</strong>
          <div style="font-size:12.5px;color:var(--text);margin-top:4px;">⏰ 폐기예정: <strong>${esc(item.expireDate)} ${esc(item.expireTime)}</strong> ${item.tts30 || item.tts10 ? '· 🔊 TTS(' + [item.tts30 ? '30분전' : '', item.tts10 ? '10분전' : ''].filter(Boolean).join('/') + ')' : ''}</div>
          ${item.memo ? `<div style="font-size:12px;color:var(--muted);margin-top:2px;">📌 ${esc(item.memo)}</div>` : ''}
          ${photoHtml}
          <div style="font-size:11.5px;color:var(--muted);margin-top:3px;">✍️ 등록: <strong>${esc(item.createdBy || "-")}</strong> (${esc(item.createdAt || "")})${item.done && item.doneBy ? ` · ✅ 폐기처리: ${esc(item.doneBy)} (${esc(item.doneAt || "")})` : ""}</div>
        </div>
        <div style="display:flex;flex-direction:column;gap:4px;align-items:flex-end;">
          <button class="btn-xs ${item.done ? '' : 'primary'}" onclick="toggleExpiryDone('${esc(item.id)}')">${item.done ? '완료취소' : '✅ 폐기완료'}</button>
          ${admin ? `<div style="display:flex;gap:4px;"><button class="btn-xs" onclick="openExpiryEditor('${esc(item.id)}')">✏️ 수정</button><button class="btn-xs danger" onclick="deleteExpiryItem('${esc(item.id)}')">🗑️</button></div>` : ''}
        </div>
      </div>
    `;
  }).join("");
}

async function addExpiryItem() {
  if (!currentUser) return openLoginModal();
  const productName = document.getElementById("expProdName").value.trim();
  const category = document.getElementById("expCategory").value;
  const expireDate = document.getElementById("expDate").value || todayStr();
  const expireTime = document.getElementById("expTime").value || "23:30";
  const memo = document.getElementById("expMemo").value.trim();
  const tts30 = Boolean(document.getElementById("expTts30").checked);
  const tts10 = Boolean(document.getElementById("expTts10").checked);
  if (!productName) return notify("상품명을 입력해 주세요.");

  const photoB64 = pendingExpiryPhotoBase64;
  let uploadedUrl = "";
  const now = Date.now();
  if (photoB64) {
    if (DB.gasUrl) {
      notify("폐기 사진을 업로드하는 중입니다...");
      try {
        const res = await fetch(DB.gasUrl, {
          method: "POST",
          body: JSON.stringify({ action: "uploadPhoto", folder: "폐기유통기한_" + todayStr().slice(0, 7), fileName: `exp_${now}_${productName}.jpg`, base64: photoB64 })
        });
        const json = await res.json();
        if (json.status === "ok" && json.photoUrl) uploadedUrl = json.photoUrl;
      } catch (e) {}
    }
    if (!uploadedUrl && window.AndroidBridge && window.AndroidBridge.saveLocalPhoto) {
      uploadedUrl = window.AndroidBridge.saveLocalPhoto(`exp_${now}.jpg`, photoB64) || photoB64;
    } else if (!uploadedUrl) {
      uploadedUrl = photoB64;
    }
  }

  const item = {
    id: "exp_" + now,
    productName, category, expireDate, expireTime, memo,
    photoUrl: uploadedUrl,
    createdBy: currentUser.name,
    createdAt: todayStr() + " " + nowTimeStr(),
    tts30, tts10, done: false, doneBy: "", doneAt: ""
  };
  DB.expiryItems.unshift(item);
  document.getElementById("expProdName").value = "";
  document.getElementById("expMemo").value = "";
  clearPendingExpiryPhoto();
  saveDB();
  pushSingleRow("Expiry_Logs", item);
  registerNativeAlarms();
  updateHomeBadges();
  renderExpiryScreen();
  notify("폐기 예정 상품이 등록되었습니다.");
}''',
        "expiry photo JS",
    )

    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    patch_build_gradle()
    patch_main_activity()
    patch_code_gs()
    patch_index_html()
    print("v1.9.1 PATCH COMPLETE!")

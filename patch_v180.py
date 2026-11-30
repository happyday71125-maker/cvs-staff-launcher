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
    s = re.sub(r"versionCode\s+\d+", "versionCode 9", s)
    s = re.sub(r'versionName\s+"[^"]+"', 'versionName "1.8.0"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_manifest():
    p = os.path.join(ROOT, "app/src/main/AndroidManifest.xml")
    s = open(p, encoding="utf-8").read()
    if "FOREGROUND_SERVICE_DATA_SYNC" not in s:
        s = sub_once(
            s,
            r'<uses-permission android:name="android\.permission\.WAKE_LOCK" />',
            '<uses-permission android:name="android.permission.WAKE_LOCK" />\n    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />\n    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_DATA_SYNC" />',
            "manifest perms",
        )
    if ".BgSyncService" not in s:
        s = sub_once(
            s,
            r'<receiver\s+android:name="\.AlarmReceiver"',
            '<service\n            android:name=".BgSyncService"\n            android:exported="false"\n            android:foregroundServiceType="dataSync" />\n\n        <receiver\n            android:name=".AlarmReceiver"',
            "manifest service",
        )
    open(p, "w", encoding="utf-8").write(s)

def patch_boot_receiver():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/BootReceiver.kt")
    s = open(p, encoding="utf-8").read()
    if "BgSyncService.syncServiceState" not in s:
        s = sub_once(s, r"AlarmScheduler\.rescheduleAll\(context\)", "AlarmScheduler.rescheduleAll(context)\n            BgSyncService.syncServiceState(context)", "boot")
    open(p, "w", encoding="utf-8").write(s)

def patch_main_activity():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
    s = open(p, encoding="utf-8").read()
    if "updateBgSyncConfig" in s:
        return
    s = sub_once(
        s,
        r'addOnNewIntentListener\(Consumer\s*\{\s*newIntent\s*->.*?\}\)',
        '''addOnNewIntentListener(Consumer { newIntent ->
            setIntent(newIntent)
            if (::webView.isInitialized) {
                val targetScreen = newIntent?.getStringExtra("open_screen")
                if (!targetScreen.isNullOrBlank()) {
                    val safe = targetScreen.replace("'", "")
                    webView.evaluateJavascript("window.onAndroidNotificationTap && window.onAndroidNotificationTap('$safe');", null)
                } else {
                    webView.evaluateJavascript("window.onAndroidHomePressed && window.onAndroidHomePressed();", null)
                }
            }
        })''',
        "MainActivity onNewIntent",
    )
    s = re.sub(r'"1\.\d+\.\d+ \(Build \d+\)"', '"1.8.0 (Build 9)"', s)
    s = sub_once(
        s,
        r'@JavascriptInterface\s+fun getAppVersion\(\): String \{',
        '''@JavascriptInterface
        fun updateBgSyncConfig(configJson: String) {
            BgSyncService.saveConfig(this@MainActivity, configJson)
            BgSyncService.syncServiceState(this@MainActivity)
        }

        @JavascriptInterface
        fun getBgSyncStatus(): String {
            return BgSyncService.getStatusJson(this@MainActivity)
        }

        @JavascriptInterface
        fun consumeLaunchScreen(): String {
            val sName = intent?.getStringExtra("open_screen").orEmpty()
            if (sName.isNotBlank()) intent?.removeExtra("open_screen")
            return sName
        }

        @JavascriptInterface
        fun getAppVersion(): String {''',
        "MainActivity bridge",
    )
    open(p, "w", encoding="utf-8").write(s)

def patch_index_html():
    p = os.path.join(ROOT, "app/src/main/assets/www/index.html")
    s = open(p, encoding="utf-8").read()
    if "bgSyncIntervalSelect" in s:
        return

    s = sub_once(
        s,
        r"\.chat-input-bar\s*\{[^\}]*\}",
        ".chat-input-bar { display: flex; gap: 6px; align-items: center; flex-wrap: nowrap; }\n"
        "  .chat-bubble.urgent { background: #FEF2F2 !important; border: 2px solid #EF4444; color: #7F1D1D !important; }\n"
        "  .chat-urgent-tag { display: inline-block; background: #DC2626; color: #FFFFFF; font-size: 11px; font-weight: 800; padding: 1px 6px; border-radius: 999px; margin-bottom: 4px; }\n"
        "  .chat-photo-img { display: block; max-width: 210px; max-height: 220px; border-radius: 10px; margin-top: 6px; object-fit: cover; cursor: pointer; border: 1px solid rgba(0,0,0,0.1); }\n"
        "  .btn-urgent-toggle { padding: 8px 10px; border-radius: 10px; border: 1.5px solid #CBD5E1; background: #F8FAFC; color: #475569; font-weight: 800; font-size: 12.5px; cursor: pointer; white-space: nowrap; }\n"
        "  .btn-urgent-toggle.active { background: #DC2626; border-color: #B91C1C; color: #FFFFFF; }\n"
        "  .chat-photo-preview-bar { display: none; align-items: center; gap: 8px; background: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 10px; padding: 6px 10px; margin-bottom: 8px; }\n"
        "  .chat-photo-preview-bar img { width: 46px; height: 46px; object-fit: cover; border-radius: 8px; }",
        "chat CSS",
    )

    s = sub_once(
        s,
        r'<div[^>]*>\s*<div>\s*<span[^>]*>포스\(POS\) 기준 시재금</span>.*?resetCashInputs\(\).*?</div>\s*</div>',
        '''<div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:12px;flex-wrap:wrap;gap:8px;">
      <div style="flex:1;min-width:185px;">
        <label for="baseCashInput" style="margin:0 0 4px;font-size:12.5px;color:var(--muted);font-weight:700;">포스(POS) 기준 시재금 (바로 수정 가능)</label>
        <div style="display:flex;align-items:center;gap:6px;">
          <input type="number" inputmode="numeric" id="baseCashInput" class="input" style="margin:0;font-size:18px;font-weight:900;color:var(--primary);padding:8px 10px;flex:1;" value="150000" oninput="onBaseCashInlineChange()" />
          <span style="font-size:15px;font-weight:800;color:var(--primary);">원</span>
        </div>
      </div>
      <div style="display:flex;gap:6px;padding-bottom:2px;">
        <button class="btn-xs" onclick="resetCashInputs()">🔄 수량 초기화</button>
      </div>
    </div>''',
        "cash inline baseCash",
    )

    s = sub_once(
        s,
        r'<div id="chatMessagesBox" class="chat-box"></div>\s*<div class="chat-input-bar">.*?</div>',
        '''<div id="chatMessagesBox" class="chat-box"></div>
    <div id="chatPhotoPreviewBar" class="chat-photo-preview-bar">
      <img id="chatPhotoPreviewImg" src="" alt="첨부 사진" />
      <div style="flex:1;font-size:12.5px;color:#334155;font-weight:700;">사진 첨부 준비됨</div>
      <button class="btn-xs danger" onclick="clearPendingChatPhoto()">✕ 취소</button>
    </div>
    <div class="chat-input-bar">
      <button type="button" id="chatUrgentBtn" class="btn-urgent-toggle" onclick="toggleChatUrgentMode()">🚨 긴급</button>
      <button type="button" class="btn btn-outline" style="padding:8px 10px;font-size:15px;" onclick="triggerChatPhotoPicker()" title="사진 첨부">📷</button>
      <input type="file" id="chatPhotoInput" accept="image/*" style="display:none;" onchange="handleChatPhotoSelected(event)" />
      <input id="chatTextInput" class="input" style="margin-bottom:0;flex:1;min-width:0;" placeholder="메시지를 입력하세요..." onkeydown="if(event.key==='Enter') sendChatMessage();" />
      <button class="btn" style="padding:10px 14px;white-space:nowrap;" onclick="sendChatMessage()">전송</button>
    </div>''',
        "chat UI",
    )

    s = sub_once(
        s,
        r'<div class="card">\s*<h3[^>]*>⏱️ 10분 자동 동기화 설정</h3>',
        '''<div class="card">
    <h3 style="margin-top:0;">🔔 백그라운드 톡방 · 출퇴근 알림 설정</h3>
    <p style="font-size:12.5px;color:var(--muted);margin:0 0 10px;">앱을 보지 않을 때도 설정한 간격으로 시트를 확인해 새 톡방 메시지와 출퇴근 알림을 띄웁니다. (기본 3분 · 무료 할당량 안전)</p>
    <label for="bgSyncIntervalSelect" style="margin-top:0;">백그라운드 확인 간격</label>
    <select id="bgSyncIntervalSelect" class="input" onchange="saveBgSyncSettings()">
      <option value="3">3분마다 확인 (기본 권장)</option>
      <option value="5">5분마다 확인</option>
      <option value="10">10분마다 확인</option>
      <option value="0">끄기 (앱을 열었을 때만 동기화)</option>
    </select>
    <div style="background:#F8FAFC;border:1px solid var(--border);border-radius:10px;padding:10px;margin-bottom:10px;">
      <label style="display:flex;align-items:center;gap:8px;margin:0 0 8px;font-size:14px;color:var(--text);">
        <input type="checkbox" id="bgDndToggle" style="width:18px;height:18px;" onchange="saveBgSyncSettings()" />
        <span>🌙 방해금지(야간 무음) 시간대 설정</span>
      </label>
      <div class="row" style="margin-bottom:8px;">
        <div><label style="margin:0 0 4px;font-size:12px;">무음 시작</label><input type="time" id="bgDndStart" class="input" style="margin:0;" value="23:00" onchange="saveBgSyncSettings()" /></div>
        <div><label style="margin:0 0 4px;font-size:12px;">무음 종료</label><input type="time" id="bgDndEnd" class="input" style="margin:0;" value="07:00" onchange="saveBgSyncSettings()" /></div>
      </div>
      <label style="display:flex;align-items:center;gap:8px;margin:0;font-size:13px;color:#B91C1C;font-weight:700;">
        <input type="checkbox" id="bgDndAllowUrgent" style="width:18px;height:18px;" onchange="saveBgSyncSettings()" />
        <span>🚨 [긴급] 메시지는 무음 시간에도 알림 울리기</span>
      </label>
    </div>
    <div id="bgAdminAttAlertWrap" style="display:none;margin-bottom:8px;">
      <label style="display:flex;align-items:center;gap:8px;margin:0;font-size:14px;color:var(--text);">
        <input type="checkbox" id="bgAdminAttToggle" style="width:18px;height:18px;" onchange="saveBgSyncSettings()" />
        <span>🟢 관리자용 근무자 출근·퇴근 실시간 알림 받기</span>
      </label>
    </div>
    <p id="bgSyncStatusInfo" style="font-size:12.5px;color:var(--primary);font-weight:700;margin:6px 0 0;"></p>
  </div>
  <div class="card">
    <h3 style="margin-top:0;">⏱️ 10분 자동 동기화 설정</h3>''',
        "bgSync card",
    )

    s = sub_once(
        s,
        r'shiftCategories:\s*\[[^\]]*\]',
        'shiftCategories: ["오픈", "미들", "야간"],\n    bgSyncEnabled: true,\n    bgSyncIntervalMin: 3,\n    dndEnabled: false,\n    dndStart: "23:00",\n    dndEnd: "07:00",\n    dndAllowUrgent: true,\n    adminAttAlertEnabled: true',
        "DEFAULT_DB.settings",
    )

    s = sub_once(
        s,
        r'function renderCashScreen\(\)\s*\{.*?btnEditBaseCash[^\n]*\n',
        '''function renderCashScreen() {
  const base = Number(DB.settings.baseCash || 150000);
  const baseInp = document.getElementById("baseCashInput");
  if (baseInp && document.activeElement !== baseInp) baseInp.value = String(base);
''',
        "renderCashScreen",
    )

    s = sub_once(
        s,
        r'function editBaseCash\(\)\s*\{\s*if\s*\(!isAdmin\(\)\)\s*return;',
        '''function onBaseCashInlineChange() {
  const el = document.getElementById("baseCashInput");
  const raw = parseInt((el && el.value) ? el.value : "0", 10);
  DB.settings.baseCash = isNaN(raw) || raw < 0 ? 0 : raw;
  saveDB();
  recalcCash();
}
function editBaseCash() {''',
        "onBaseCashInlineChange",
    )

    s = re.sub(r'Web Preview 1\.\d+\.\d+', 'Web Preview 1.8.0', s)
    s = sub_once(
        s,
        r'const autoSyncOn\s*=\s*st\.autoSyncEnabled\s*!==\s*false;',
        '''const bgInterval = (st.bgSyncEnabled === false) ? 0 : Number(st.bgSyncIntervalMin !== undefined ? st.bgSyncIntervalMin : 3);
  const bgSel = document.getElementById("bgSyncIntervalSelect");
  if (bgSel) bgSel.value = String([0, 3, 5, 10].includes(bgInterval) ? bgInterval : 3);
  const dndChk = document.getElementById("bgDndToggle");
  if (dndChk) dndChk.checked = Boolean(st.dndEnabled);
  const dndS = document.getElementById("bgDndStart");
  if (dndS) dndS.value = st.dndStart || "23:00";
  const dndE = document.getElementById("bgDndEnd");
  if (dndE) dndE.value = st.dndEnd || "07:00";
  const dndUrg = document.getElementById("bgDndAllowUrgent");
  if (dndUrg) dndUrg.checked = st.dndAllowUrgent !== false;
  const attWrap = document.getElementById("bgAdminAttAlertWrap");
  if (attWrap) attWrap.style.display = isAdmin() ? "block" : "none";
  const attChk = document.getElementById("bgAdminAttToggle");
  if (attChk) attChk.checked = st.adminAttAlertEnabled !== false;
  const bgInfo = document.getElementById("bgSyncStatusInfo");
  if (bgInfo) {
    if (!DB.gasUrl) bgInfo.textContent = "⚠️ 구글 웹 앱 URL을 먼저 저장하면 백그라운드 알림이 자동으로 켜집니다.";
    else if (bgInterval <= 0) bgInfo.textContent = "⏸️ 백그라운드 알림 꺼짐 (앱을 열었을 때만 확인)";
    else bgInfo.textContent = `✅ 백그라운드 대기 활성 (${bgInterval}분 간격${st.dndEnabled ? " · 무음 " + (st.dndStart || "23:00") + "~" + (st.dndEnd || "07:00") : ""})`;
  }

  const autoSyncOn = st.autoSyncEnabled !== false;''',
        "renderSyncScreen",
    )

    s = sub_once(
        s,
        r'(function toggleAutoCleanupSetting\(\)\s*\{.*?\n\})',
        '',
        "placeholder_skip",
    ) if False else s

    m_tc = re.search(r'function toggleAutoCleanupSetting\(\)\s*\{.*?\n\}', s, re.S)
    if not m_tc:
        raise RuntimeError("Anchor not found for [toggleAutoCleanupSetting]")
    add_fn = '''

function saveBgSyncSettings() {
  const sel = document.getElementById("bgSyncIntervalSelect");
  const intervalMin = sel ? parseInt(sel.value || "3", 10) : 3;
  DB.settings.bgSyncEnabled = intervalMin > 0;
  DB.settings.bgSyncIntervalMin = intervalMin > 0 ? intervalMin : 0;
  DB.settings.dndEnabled = Boolean((document.getElementById("bgDndToggle") || {}).checked);
  DB.settings.dndStart = (document.getElementById("bgDndStart") || {}).value || "23:00";
  DB.settings.dndEnd = (document.getElementById("bgDndEnd") || {}).value || "07:00";
  DB.settings.dndAllowUrgent = Boolean((document.getElementById("bgDndAllowUrgent") || {}).checked);
  const attEl = document.getElementById("bgAdminAttToggle");
  if (attEl) DB.settings.adminAttAlertEnabled = Boolean(attEl.checked);
  saveDB();
  syncNativeBgConfig();
  renderSyncScreen();
  notify(intervalMin > 0 ? `백그라운드 알림이 ${intervalMin}분 간격으로 설정되었습니다.` : "백그라운드 알림이 꺼졌습니다.");
}

function syncNativeBgConfig() {
  if (!window.AndroidBridge || !window.AndroidBridge.updateBgSyncConfig) return;
  try {
    const st = DB.settings || DEFAULT_DB.settings;
    const intervalMin = (st.bgSyncEnabled === false) ? 0 : Number(st.bgSyncIntervalMin !== undefined ? st.bgSyncIntervalMin : 3);
    let maxChatTs = 0;
    (DB.chatMessages || []).forEach(m => { const t = Number(m.timestampMs || 0); if (t > maxChatTs) maxChatTs = t; });
    window.AndroidBridge.updateBgSyncConfig(JSON.stringify({
      gasUrl: DB.gasUrl || "", enabled: intervalMin > 0, intervalMin,
      dndEnabled: Boolean(st.dndEnabled), dndStart: st.dndStart || "23:00", dndEnd: st.dndEnd || "07:00",
      dndAllowUrgent: st.dndAllowUrgent !== false, adminAttAlert: st.adminAttAlertEnabled !== false,
      userId: currentUser ? (currentUser.id || "") : "", userName: currentUser ? (currentUser.name || "") : "",
      userRole: currentUser ? (currentUser.role || "staff") : "staff", lastChatTs: maxChatTs
    }));
  } catch (e) {}
}

window.onAndroidNotificationTap = function(targetScreen) {
  go(targetScreen === "chat" ? "chat" : (targetScreen === "records" ? "records" : "home"));
};'''
    s = s[:m_tc.end()] + add_fn + s[m_tc.end():]

    s = sub_once(s, r'function updateTopBar\(\)\s*\{', 'function updateTopBar() {\n  if (typeof syncNativeBgConfig === "function") syncNativeBgConfig();', "updateTopBar hook")

    s = sub_once(
        s,
        r'function renderChatMessages\(\)\s*\{.*?(?=\s*async function pollChatFromGoogle)',
        '''let chatUrgentMode = false;
let pendingChatPhotoBase64 = "";

function toggleChatUrgentMode() {
  chatUrgentMode = !chatUrgentMode;
  const btn = document.getElementById("chatUrgentBtn");
  if (btn) btn.classList.toggle("active", chatUrgentMode);
}
function triggerChatPhotoPicker() {
  if (!currentUser) return openLoginModal();
  const inp = document.getElementById("chatPhotoInput");
  if (inp) { inp.value = ""; inp.click(); }
}
function handleChatPhotoSelected(event) {
  const file = event && event.target && event.target.files ? event.target.files[0] : null;
  if (!file) return;
  compressImageFile(file, 1080, 0.78, function(base64) {
    pendingChatPhotoBase64 = base64;
    const bar = document.getElementById("chatPhotoPreviewBar");
    const img = document.getElementById("chatPhotoPreviewImg");
    if (img) img.src = base64;
    if (bar) bar.style.display = "flex";
  });
}
function clearPendingChatPhoto() {
  pendingChatPhotoBase64 = "";
  const bar = document.getElementById("chatPhotoPreviewBar");
  const img = document.getElementById("chatPhotoPreviewImg");
  if (img) img.src = "";
  if (bar) bar.style.display = "none";
}

function renderChatMessages() {
  pruneLocalChatMessages();
  const box = document.getElementById("chatMessagesBox");
  if (!box) return;
  const msgs = (DB.chatMessages || []).slice().sort((a, b) => Number(a.timestampMs || 0) - Number(b.timestampMs || 0));
  if (!msgs.length) {
    box.innerHTML = "<div style='text-align:center;color:#64748B;padding:28px 10px;font-size:13px;'>아직 대화가 없습니다. 첫 메시지를 보내 보세요!</div>";
    return;
  }
  const myId = currentUser ? currentUser.id : "";
  const myName = currentUser ? currentUser.name : "";
  box.innerHTML = msgs.map(m => {
    const isMine = (myId && m.senderId === myId) || (myName && m.senderName === myName);
    const roleTag = m.senderRole === "admin" ? " [관리자]" : "";
    const isUrgent = m.urgent === true || String(m.urgent).toLowerCase() === "true";
    const rawPhoto = m.photoUrl || "";
    const dispPhoto = rawPhoto ? (typeof normalizeDisplayPhotoUrl === "function" ? normalizeDisplayPhotoUrl(rawPhoto) : rawPhoto) : "";
    const photoHtml = dispPhoto ? `<img class="chat-photo-img" src="${esc(dispPhoto)}" referrerpolicy="no-referrer" alt="톡방 사진" onclick="openPhotoViewer('${esc(dispPhoto)}', '${esc((m.senderName || "근무자") + " · " + String(m.createdAt || "").slice(5, 16))}')" />` : "";
    return `
      <div class="chat-row ${isMine ? "mine" : "other"}">
        ${isMine ? "" : `<div class="chat-sender">${esc(m.senderName || "근무자")}${roleTag}</div>`}
        <div class="chat-bubble ${isUrgent ? "urgent" : ""}">
          ${isUrgent ? `<div class="chat-urgent-tag">🚨 긴급</div>` : ""}
          ${m.text ? `<div>${esc(m.text)}</div>` : ""}
          ${photoHtml}
        </div>
        <div class="chat-time">${esc(String(m.createdAt || "").slice(5, 16))}</div>
      </div>
    `;
  }).join("");
  box.scrollTop = box.scrollHeight;
}

async function sendChatMessage() {
  if (!currentUser) return openLoginModal();
  const inp = document.getElementById("chatTextInput");
  const text = (inp.value || "").trim();
  const photoB64 = pendingChatPhotoBase64;
  if (!text && !photoB64) return;
  const isUrgent = Boolean(chatUrgentMode);
  const now = Date.now();
  let uploadedUrl = "";
  if (photoB64) {
    if (DB.gasUrl) {
      notify("사진을 업로드하는 중입니다...");
      try {
        const res = await fetch(DB.gasUrl, {
          method: "POST",
          body: JSON.stringify({ action: "uploadPhoto", folder: "매장톡방_" + todayStr().slice(0, 7), fileName: `chat_${now}_${currentUser.name}.jpg`, base64: photoB64 })
        });
        const json = await res.json();
        if (json.status === "ok" && json.photoUrl) uploadedUrl = json.photoUrl;
      } catch (e) {}
    }
    if (!uploadedUrl && window.AndroidBridge && window.AndroidBridge.saveLocalPhoto) {
      uploadedUrl = window.AndroidBridge.saveLocalPhoto(`chat_${now}.jpg`, photoB64) || photoB64;
    } else if (!uploadedUrl) {
      uploadedUrl = photoB64;
    }
  }
  const msg = {
    id: "msg_" + now + "_" + Math.floor(Math.random() * 1000),
    createdAt: todayStr() + " " + nowTimeStr(),
    timestampMs: now,
    senderId: currentUser.id,
    senderName: currentUser.name,
    senderRole: currentUser.role || "staff",
    text, urgent: isUrgent, photoUrl: uploadedUrl
  };
  inp.value = "";
  clearPendingChatPhoto();
  if (chatUrgentMode) toggleChatUrgentMode();
  DB.chatMessages.push(msg);
  markChatAsRead();
  saveDB();
  syncNativeBgConfig();
  renderChatMessages();
  await pushSingleRow("Chat_Messages", msg);
  setTimeout(() => pollChatFromGoogle(true), 1200);
}
''',
        "chat render+send",
    )

    s = sub_once(
        s,
        r'window\.onAndroidResume\s*=\s*function\(\)\s*\{',
        '''window.onAndroidResume = function() {
  if (window.AndroidBridge && window.AndroidBridge.consumeLaunchScreen) {
    const ls = window.AndroidBridge.consumeLaunchScreen();
    if (ls && window.onAndroidNotificationTap) window.onAndroidNotificationTap(ls);
  }
  if (typeof syncNativeBgConfig === "function") syncNativeBgConfig();''',
        "onAndroidResume hook",
    )

    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    patch_build_gradle()
    patch_manifest()
    patch_boot_receiver()
    patch_main_activity()
    patch_index_html()
    print("v1.8.0 PATCH COMPLETE!"))
def replace_once(text, old, new, label):
    if old not in text:
        raise RuntimeError(f"Anchor not found for [{label}]")
    return text.replace(old, new, 1)

def patch_build_gradle():
    p = os.path.join(ROOT, "app/build.gradle")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"versionCode\s+\d+", "versionCode 9", s)
    s = re.sub(r'versionName\s+"[^"]+"', 'versionName "1.8.0"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_manifest():
    p = os.path.join(ROOT, "app/src/main/AndroidManifest.xml")
    s = open(p, encoding="utf-8").read()
    if "FOREGROUND_SERVICE_DATA_SYNC" not in s:
        s = replace_once(
            s,
            '<uses-permission android:name="android.permission.WAKE_LOCK" />',
            '<uses-permission android:name="android.permission.WAKE_LOCK" />\n    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />\n    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_DATA_SYNC" />',
            "manifest perms",
        )
    if ".BgSyncService" not in s:
        s = replace_once(
            s,
            '<receiver\n            android:name=".AlarmReceiver"',
            '<service\n            android:name=".BgSyncService"\n            android:exported="false"\n            android:foregroundServiceType="dataSync" />\n\n        <receiver\n            android:name=".AlarmReceiver"',
            "manifest service",
        )
    open(p, "w", encoding="utf-8").write(s)

def patch_boot_receiver():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/BootReceiver.kt")
    s = open(p, encoding="utf-8").read()
    if "BgSyncService.syncServiceState" not in s:
        s = replace_once(s, "AlarmScheduler.rescheduleAll(context)", "AlarmScheduler.rescheduleAll(context)\n            BgSyncService.syncServiceState(context)", "boot")
    open(p, "w", encoding="utf-8").write(s)

def patch_main_activity():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
    s = open(p, encoding="utf-8").read()
    if "updateBgSyncConfig" in s:
        return
    s = replace_once(
        s,
        '''        addOnNewIntentListener(Consumer { newIntent ->
            setIntent(newIntent)
            if (::webView.isInitialized) {
                webView.evaluateJavascript("window.onAndroidHomePressed && window.onAndroidHomePressed();", null)
            }
        })''',
        '''        addOnNewIntentListener(Consumer { newIntent ->
            setIntent(newIntent)
            if (::webView.isInitialized) {
                val targetScreen = newIntent?.getStringExtra("open_screen")
                if (!targetScreen.isNullOrBlank()) {
                    val safe = targetScreen.replace("'", "")
                    webView.evaluateJavascript("window.onAndroidNotificationTap && window.onAndroidNotificationTap('$safe');", null)
                } else {
                    webView.evaluateJavascript("window.onAndroidHomePressed && window.onAndroidHomePressed();", null)
                }
            }
        })''',
        "MainActivity onNewIntent",
    )
    s = re.sub(r'"1\.\d+\.\d+ \(Build \d+\)"', '"1.8.0 (Build 9)"', s)
    s = replace_once(
        s,
        '        @JavascriptInterface\n        fun getAppVersion(): String {',
        '''        @JavascriptInterface
        fun updateBgSyncConfig(configJson: String) {
            BgSyncService.saveConfig(this@MainActivity, configJson)
            BgSyncService.syncServiceState(this@MainActivity)
        }

        @JavascriptInterface
        fun getBgSyncStatus(): String {
            return BgSyncService.getStatusJson(this@MainActivity)
        }

        @JavascriptInterface
        fun consumeLaunchScreen(): String {
            val sName = intent?.getStringExtra("open_screen").orEmpty()
            if (sName.isNotBlank()) intent?.removeExtra("open_screen")
            return sName
        }

        @JavascriptInterface
        fun getAppVersion(): String {''',
        "MainActivity bridge",
    )
    open(p, "w", encoding="utf-8").write(s)

def patch_index_html():
    p = os.path.join(ROOT, "app/src/main/assets/www/index.html")
    s = open(p, encoding="utf-8").read()
    if "bgSyncIntervalSelect" in s:
        return

    s = replace_once(
        s,
        "  .chat-input-bar { display: flex; gap: 6px; align-items: center; }",
        "  .chat-input-bar { display: flex; gap: 6px; align-items: center; flex-wrap: nowrap; }\n"
        "  .chat-bubble.urgent { background: #FEF2F2 !important; border: 2px solid #EF4444; color: #7F1D1D !important; }\n"
        "  .chat-urgent-tag { display: inline-block; background: #DC2626; color: #FFFFFF; font-size: 11px; font-weight: 800; padding: 1px 6px; border-radius: 999px; margin-bottom: 4px; }\n"
        "  .chat-photo-img { display: block; max-width: 210px; max-height: 220px; border-radius: 10px; margin-top: 6px; object-fit: cover; cursor: pointer; border: 1px solid rgba(0,0,0,0.1); }\n"
        "  .btn-urgent-toggle { padding: 8px 10px; border-radius: 10px; border: 1.5px solid #CBD5E1; background: #F8FAFC; color: #475569; font-weight: 800; font-size: 12.5px; cursor: pointer; white-space: nowrap; }\n"
        "  .btn-urgent-toggle.active { background: #DC2626; border-color: #B91C1C; color: #FFFFFF; }\n"
        "  .chat-photo-preview-bar { display: none; align-items: center; gap: 8px; background: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 10px; padding: 6px 10px; margin-bottom: 8px; }\n"
        "  .chat-photo-preview-bar img { width: 46px; height: 46px; object-fit: cover; border-radius: 8px; }",
        "chat CSS",
    )

    s = replace_once(
        s,
        '''    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px;">
      <div>
        <span style="font-size:13px;color:var(--muted);font-weight:700;">포스(POS) 기준 시재금</span>
        <div style="font-size:20px;font-weight:900;color:var(--primary);" id="baseCashDisplay">150,000원</div>
      </div>
      <div style="display:flex;gap:6px;">
        <button class="btn-xs primary" id="btnEditBaseCash" style="display:none;" onclick="editBaseCash()">✏️ 기준금 수정</button>
        <button class="btn-xs" onclick="resetCashInputs()">🔄 수량 초기화</button>
      </div>
    </div>''',
        '''    <div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:12px;flex-wrap:wrap;gap:8px;">
      <div style="flex:1;min-width:185px;">
        <label for="baseCashInput" style="margin:0 0 4px;font-size:12.5px;color:var(--muted);font-weight:700;">포스(POS) 기준 시재금 (바로 수정 가능)</label>
        <div style="display:flex;align-items:center;gap:6px;">
          <input type="number" inputmode="numeric" id="baseCashInput" class="input" style="margin:0;font-size:18px;font-weight:900;color:var(--primary);padding:8px 10px;flex:1;" value="150000" oninput="onBaseCashInlineChange()" />
          <span style="font-size:15px;font-weight:800;color:var(--primary);">원</span>
        </div>
      </div>
      <div style="display:flex;gap:6px;padding-bottom:2px;">
        <button class="btn-xs" onclick="resetCashInputs()">🔄 수량 초기화</button>
      </div>
    </div>''',
        "cash inline baseCash",
    )

    s = replace_once(
        s,
        '''    <div style="font-size:12px;color:var(--muted);margin-bottom:8px;">
      🟢 대화 화면에서 5초마다 자동 동기화되며, <strong>7일이 지난 대화는 시트와 기기에서 자동 초기화</strong>됩니다.
    </div>
    <div id="chatMessagesBox" class="chat-box"></div>
    <div class="chat-input-bar">
      <input id="chatTextInput" class="input" style="margin-bottom:0;flex:1;" placeholder="메시지를 입력하세요..." onkeydown="if(event.key==='Enter') sendChatMessage();" />
      <button class="btn" onclick="sendChatMessage()">전송</button>
    </div>''',
        '''    <div style="font-size:12px;color:var(--muted);margin-bottom:8px;">
      🟢 대화 화면에서 5초마다 자동 동기화되며, 화면을 닫아도 설정된 주기(기본 3분)로 백그라운드 알림을 받습니다. <strong>7일 경과 대화는 자동 초기화</strong>됩니다.
    </div>
    <div id="chatMessagesBox" class="chat-box"></div>
    <div id="chatPhotoPreviewBar" class="chat-photo-preview-bar">
      <img id="chatPhotoPreviewImg" src="" alt="첨부 사진" />
      <div style="flex:1;font-size:12.5px;color:#334155;font-weight:700;">사진 첨부 준비됨</div>
      <button class="btn-xs danger" onclick="clearPendingChatPhoto()">✕ 취소</button>
    </div>
    <div class="chat-input-bar">
      <button type="button" id="chatUrgentBtn" class="btn-urgent-toggle" onclick="toggleChatUrgentMode()">🚨 긴급</button>
      <button type="button" class="btn btn-outline" style="padding:8px 10px;font-size:15px;" onclick="triggerChatPhotoPicker()" title="사진 첨부">📷</button>
      <input type="file" id="chatPhotoInput" accept="image/*" style="display:none;" onchange="handleChatPhotoSelected(event)" />
      <input id="chatTextInput" class="input" style="margin-bottom:0;flex:1;min-width:0;" placeholder="메시지를 입력하세요..." onkeydown="if(event.key==='Enter') sendChatMessage();" />
      <button class="btn" style="padding:10px 14px;white-space:nowrap;" onclick="sendChatMessage()">전송</button>
    </div>''',
        "chat UI",
    )

    s = replace_once(
        s,
        '  <div class="card">\n    <h3 style="margin-top:0;">⏱️ 10분 자동 동기화 설정</h3>',
        '''  <div class="card">
    <h3 style="margin-top:0;">🔔 백그라운드 톡방 · 출퇴근 알림 설정</h3>
    <p style="font-size:12.5px;color:var(--muted);margin:0 0 10px;">앱을 보지 않을 때도 설정한 간격으로 시트를 확인해 새 톡방 메시지와 출퇴근 알림을 띄웁니다. (기본 3분 · 무료 할당량 안전)</p>
    <label for="bgSyncIntervalSelect" style="margin-top:0;">백그라운드 확인 간격</label>
    <select id="bgSyncIntervalSelect" class="input" onchange="saveBgSyncSettings()">
      <option value="3">3분마다 확인 (기본 권장)</option>
      <option value="5">5분마다 확인</option>
      <option value="10">10분마다 확인</option>
      <option value="0">끄기 (앱을 열었을 때만 동기화)</option>
    </select>
    <div style="background:#F8FAFC;border:1px solid var(--border);border-radius:10px;padding:10px;margin-bottom:10px;">
      <label style="display:flex;align-items:center;gap:8px;margin:0 0 8px;font-size:14px;color:var(--text);">
        <input type="checkbox" id="bgDndToggle" style="width:18px;height:18px;" onchange="saveBgSyncSettings()" />
        <span>🌙 방해금지(야간 무음) 시간대 설정</span>
      </label>
      <div class="row" style="margin-bottom:8px;">
        <div><label style="margin:0 0 4px;font-size:12px;">무음 시작</label><input type="time" id="bgDndStart" class="input" style="margin:0;" value="23:00" onchange="saveBgSyncSettings()" /></div>
        <div><label style="margin:0 0 4px;font-size:12px;">무음 종료</label><input type="time" id="bgDndEnd" class="input" style="margin:0;" value="07:00" onchange="saveBgSyncSettings()" /></div>
      </div>
      <label style="display:flex;align-items:center;gap:8px;margin:0;font-size:13px;color:#B91C1C;font-weight:700;">
        <input type="checkbox" id="bgDndAllowUrgent" style="width:18px;height:18px;" onchange="saveBgSyncSettings()" />
        <span>🚨 [긴급] 메시지는 무음 시간에도 알림 울리기</span>
      </label>
    </div>
    <div id="bgAdminAttAlertWrap" style="display:none;margin-bottom:8px;">
      <label style="display:flex;align-items:center;gap:8px;margin:0;font-size:14px;color:var(--text);">
        <input type="checkbox" id="bgAdminAttToggle" style="width:18px;height:18px;" onchange="saveBgSyncSettings()" />
        <span>🟢 관리자용 근무자 출근·퇴근 실시간 알림 받기</span>
      </label>
    </div>
    <p id="bgSyncStatusInfo" style="font-size:12.5px;color:var(--primary);font-weight:700;margin:6px 0 0;"></p>
  </div>
  <div class="card">
    <h3 style="margin-top:0;">⏱️ 10분 자동 동기화 설정</h3>''',
        "bgSync card",
    )

    s = replace_once(
        s,
        '    maxPhotosPerTask: 3,\n    shiftCategories: ["오픈", "미들", "야간"]\n  },',
        '    maxPhotosPerTask: 3,\n    shiftCategories: ["오픈", "미들", "야간"],\n    bgSyncEnabled: true,\n    bgSyncIntervalMin: 3,\n    dndEnabled: false,\n    dndStart: "23:00",\n    dndEnd: "07:00",\n    dndAllowUrgent: true,\n    adminAttAlertEnabled: true\n  },',
        "DEFAULT_DB.settings",
    )

    s = replace_once(
        s,
        '''function renderCashScreen() {
  const base = Number(DB.settings.baseCash || 150000);
  document.getElementById("baseCashDisplay").textContent = base.toLocaleString("ko-KR") + "원";
  document.getElementById("btnEditBaseCash").style.display = isAdmin() ? "inline-block" : "none";''',
        '''function renderCashScreen() {
  const base = Number(DB.settings.baseCash || 150000);
  const baseInp = document.getElementById("baseCashInput");
  if (baseInp && document.activeElement !== baseInp) baseInp.value = String(base);''',
        "renderCashScreen",
    )

    s = replace_once(
        s,
        "function editBaseCash() {\n  if (!isAdmin()) return;",
        '''function onBaseCashInlineChange() {
  const el = document.getElementById("baseCashInput");
  const raw = parseInt((el && el.value) ? el.value : "0", 10);
  DB.settings.baseCash = isNaN(raw) || raw < 0 ? 0 : raw;
  saveDB();
  recalcCash();
}
function editBaseCash() {''',
        "onBaseCashInlineChange",
    )

    s = s.replace("Web Preview 1.7.0", "Web Preview 1.8.0")
    s = replace_once(
        s,
        "  const autoSyncOn = st.autoSyncEnabled !== false;",
        '''  const bgInterval = (st.bgSyncEnabled === false) ? 0 : Number(st.bgSyncIntervalMin !== undefined ? st.bgSyncIntervalMin : 3);
  const bgSel = document.getElementById("bgSyncIntervalSelect");
  if (bgSel) bgSel.value = String([0, 3, 5, 10].includes(bgInterval) ? bgInterval : 3);
  const dndChk = document.getElementById("bgDndToggle");
  if (dndChk) dndChk.checked = Boolean(st.dndEnabled);
  const dndS = document.getElementById("bgDndStart");
  if (dndS) dndS.value = st.dndStart || "23:00";
  const dndE = document.getElementById("bgDndEnd");
  if (dndE) dndE.value = st.dndEnd || "07:00";
  const dndUrg = document.getElementById("bgDndAllowUrgent");
  if (dndUrg) dndUrg.checked = st.dndAllowUrgent !== false;
  const attWrap = document.getElementById("bgAdminAttAlertWrap");
  if (attWrap) attWrap.style.display = isAdmin() ? "block" : "none";
  const attChk = document.getElementById("bgAdminAttToggle");
  if (attChk) attChk.checked = st.adminAttAlertEnabled !== false;
  const bgInfo = document.getElementById("bgSyncStatusInfo");
  if (bgInfo) {
    if (!DB.gasUrl) bgInfo.textContent = "⚠️ 구글 웹 앱 URL을 먼저 저장하면 백그라운드 알림이 자동으로 켜집니다.";
    else if (bgInterval <= 0) bgInfo.textContent = "⏸️ 백그라운드 알림 꺼짐 (앱을 열었을 때만 확인)";
    else bgInfo.textContent = `✅ 백그라운드 대기 활성 (${bgInterval}분 간격${st.dndEnabled ? " · 무음 " + (st.dndStart || "23:00") + "~" + (st.dndEnd || "07:00") : ""})`;
  }

  const autoSyncOn = st.autoSyncEnabled !== false;''',
        "renderSyncScreen",
    )

    old_after = '''function toggleAutoCleanupSetting() {
  const checked = Boolean(document.getElementById("autoCleanupToggle").checked);
  DB.settings.autoCleanupEnabled = checked;
  DB.settings.autoCleanupDays = 30;
  saveDB();
  renderSyncScreen();
  notify(checked ? "30일 경과 백업 사진 자동 정리가 켜졌습니다." : "로컬 사진 자동 정리가 꺼졌습니다.");
}'''
    s = replace_once(
        s,
        old_after,
        old_after + '''

function saveBgSyncSettings() {
  const sel = document.getElementById("bgSyncIntervalSelect");
  const intervalMin = sel ? parseInt(sel.value || "3", 10) : 3;
  DB.settings.bgSyncEnabled = intervalMin > 0;
  DB.settings.bgSyncIntervalMin = intervalMin > 0 ? intervalMin : 0;
  DB.settings.dndEnabled = Boolean((document.getElementById("bgDndToggle") || {}).checked);
  DB.settings.dndStart = (document.getElementById("bgDndStart") || {}).value || "23:00";
  DB.settings.dndEnd = (document.getElementById("bgDndEnd") || {}).value || "07:00";
  DB.settings.dndAllowUrgent = Boolean((document.getElementById("bgDndAllowUrgent") || {}).checked);
  const attEl = document.getElementById("bgAdminAttToggle");
  if (attEl) DB.settings.adminAttAlertEnabled = Boolean(attEl.checked);
  saveDB();
  syncNativeBgConfig();
  renderSyncScreen();
  notify(intervalMin > 0 ? `백그라운드 알림이 ${intervalMin}분 간격으로 설정되었습니다.` : "백그라운드 알림이 꺼졌습니다.");
}

function syncNativeBgConfig() {
  if (!window.AndroidBridge || !window.AndroidBridge.updateBgSyncConfig) return;
  try {
    const st = DB.settings || DEFAULT_DB.settings;
    const intervalMin = (st.bgSyncEnabled === false) ? 0 : Number(st.bgSyncIntervalMin !== undefined ? st.bgSyncIntervalMin : 3);
    let maxChatTs = 0;
    (DB.chatMessages || []).forEach(m => { const t = Number(m.timestampMs || 0); if (t > maxChatTs) maxChatTs = t; });
    window.AndroidBridge.updateBgSyncConfig(JSON.stringify({
      gasUrl: DB.gasUrl || "", enabled: intervalMin > 0, intervalMin,
      dndEnabled: Boolean(st.dndEnabled), dndStart: st.dndStart || "23:00", dndEnd: st.dndEnd || "07:00",
      dndAllowUrgent: st.dndAllowUrgent !== false, adminAttAlert: st.adminAttAlertEnabled !== false,
      userId: currentUser ? (currentUser.id || "") : "", userName: currentUser ? (currentUser.name || "") : "",
      userRole: currentUser ? (currentUser.role || "staff") : "staff", lastChatTs: maxChatTs
    }));
  } catch (e) {}
}

window.onAndroidNotificationTap = function(targetScreen) {
  go(targetScreen === "chat" ? "chat" : (targetScreen === "records" ? "records" : "home"));
};''',
        "saveBgSyncSettings",
    )

    s = replace_once(s, "function updateTopBar() {", 'function updateTopBar() {\n  if (typeof syncNativeBgConfig === "function") syncNativeBgConfig();', "updateTopBar hook")

    s = replace_once(
        s,
        '''function renderChatMessages() {
  pruneLocalChatMessages();
  const box = document.getElementById("chatMessagesBox");
  if (!box) return;
  const msgs = (DB.chatMessages || []).slice().sort((a, b) => Number(a.timestampMs || 0) - Number(b.timestampMs || 0));
  if (!msgs.length) {
    box.innerHTML = "<div style='text-align:center;color:#64748B;padding:28px 10px;font-size:13px;'>아직 대화가 없습니다. 첫 메시지를 보내 보세요!</div>";
    return;
  }
  const myId = currentUser ? currentUser.id : "";
  const myName = currentUser ? currentUser.name : "";
  box.innerHTML = msgs.map(m => {
    const isMine = (myId && m.senderId === myId) || (myName && m.senderName === myName);
    const roleTag = m.senderRole === "admin" ? " [관리자]" : "";
    return `
      <div class="chat-row ${isMine ? "mine" : "other"}">
        ${isMine ? "" : `<div class="chat-sender">${esc(m.senderName || "근무자")}${roleTag}</div>`}
        <div class="chat-bubble">${esc(m.text || "")}</div>
        <div class="chat-time">${esc(String(m.createdAt || "").slice(5, 16))}</div>
      </div>
    `;
  }).join("");
  box.scrollTop = box.scrollHeight;
}

async function sendChatMessage() {
  if (!currentUser) return openLoginModal();
  const inp = document.getElementById("chatTextInput");
  const text = (inp.value || "").trim();
  if (!text) return;
  const now = Date.now();
  const msg = {
    id: "msg_" + now + "_" + Math.floor(Math.random() * 1000),
    createdAt: todayStr() + " " + nowTimeStr(),
    timestampMs: now,
    senderId: currentUser.id,
    senderName: currentUser.name,
    senderRole: currentUser.role || "staff",
    text
  };
  inp.value = "";
  DB.chatMessages.push(msg);
  markChatAsRead();
  saveDB();
  renderChatMessages();
  await pushSingleRow("Chat_Messages", msg);
  setTimeout(() => pollChatFromGoogle(true), 1200);
}''',
        '''let chatUrgentMode = false;
let pendingChatPhotoBase64 = "";

function toggleChatUrgentMode() {
  chatUrgentMode = !chatUrgentMode;
  const btn = document.getElementById("chatUrgentBtn");
  if (btn) btn.classList.toggle("active", chatUrgentMode);
}
function triggerChatPhotoPicker() {
  if (!currentUser) return openLoginModal();
  const inp = document.getElementById("chatPhotoInput");
  if (inp) { inp.value = ""; inp.click(); }
}
function handleChatPhotoSelected(event) {
  const file = event && event.target && event.target.files ? event.target.files[0] : null;
  if (!file) return;
  compressImageFile(file, 1080, 0.78, function(base64) {
    pendingChatPhotoBase64 = base64;
    const bar = document.getElementById("chatPhotoPreviewBar");
    const img = document.getElementById("chatPhotoPreviewImg");
    if (img) img.src = base64;
    if (bar) bar.style.display = "flex";
  });
}
function clearPendingChatPhoto() {
  pendingChatPhotoBase64 = "";
  const bar = document.getElementById("chatPhotoPreviewBar");
  const img = document.getElementById("chatPhotoPreviewImg");
  if (img) img.src = "";
  if (bar) bar.style.display = "none";
}

function renderChatMessages() {
  pruneLocalChatMessages();
  const box = document.getElementById("chatMessagesBox");
  if (!box) return;
  const msgs = (DB.chatMessages || []).slice().sort((a, b) => Number(a.timestampMs || 0) - Number(b.timestampMs || 0));
  if (!msgs.length) {
    box.innerHTML = "<div style='text-align:center;color:#64748B;padding:28px 10px;font-size:13px;'>아직 대화가 없습니다. 첫 메시지를 보내 보세요!</div>";
    return;
  }
  const myId = currentUser ? currentUser.id : "";
  const myName = currentUser ? currentUser.name : "";
  box.innerHTML = msgs.map(m => {
    const isMine = (myId && m.senderId === myId) || (myName && m.senderName === myName);
    const roleTag = m.senderRole === "admin" ? " [관리자]" : "";
    const isUrgent = m.urgent === true || String(m.urgent).toLowerCase() === "true";
    const rawPhoto = m.photoUrl || "";
    const dispPhoto = rawPhoto ? (typeof normalizeDisplayPhotoUrl === "function" ? normalizeDisplayPhotoUrl(rawPhoto) : rawPhoto) : "";
    const photoHtml = dispPhoto ? `<img class="chat-photo-img" src="${esc(dispPhoto)}" referrerpolicy="no-referrer" alt="톡방 사진" onclick="openPhotoViewer('${esc(dispPhoto)}', '${esc((m.senderName || "근무자") + " · " + String(m.createdAt || "").slice(5, 16))}')" />` : "";
    return `
      <div class="chat-row ${isMine ? "mine" : "other"}">
        ${isMine ? "" : `<div class="chat-sender">${esc(m.senderName || "근무자")}${roleTag}</div>`}
        <div class="chat-bubble ${isUrgent ? "urgent" : ""}">
          ${isUrgent ? `<div class="chat-urgent-tag">🚨 긴급</div>` : ""}
          ${m.text ? `<div>${esc(m.text)}</div>` : ""}
          ${photoHtml}
        </div>
        <div class="chat-time">${esc(String(m.createdAt || "").slice(5, 16))}</div>
      </div>
    `;
  }).join("");
  box.scrollTop = box.scrollHeight;
}

async function sendChatMessage() {
  if (!currentUser) return openLoginModal();
  const inp = document.getElementById("chatTextInput");
  const text = (inp.value || "").trim();
  const photoB64 = pendingChatPhotoBase64;
  if (!text && !photoB64) return;
  const isUrgent = Boolean(chatUrgentMode);
  const now = Date.now();
  let uploadedUrl = "";
  if (photoB64) {
    if (DB.gasUrl) {
      notify("사진을 업로드하는 중입니다...");
      try {
        const res = await fetch(DB.gasUrl, {
          method: "POST",
          body: JSON.stringify({ action: "uploadPhoto", folder: "매장톡방_" + todayStr().slice(0, 7), fileName: `chat_${now}_${currentUser.name}.jpg`, base64: photoB64 })
        });
        const json = await res.json();
        if (json.status === "ok" && json.photoUrl) uploadedUrl = json.photoUrl;
      } catch (e) {}
    }
    if (!uploadedUrl && window.AndroidBridge && window.AndroidBridge.saveLocalPhoto) {
      uploadedUrl = window.AndroidBridge.saveLocalPhoto(`chat_${now}.jpg`, photoB64) || photoB64;
    } else if (!uploadedUrl) {
      uploadedUrl = photoB64;
    }
  }
  const msg = {
    id: "msg_" + now + "_" + Math.floor(Math.random() * 1000),
    createdAt: todayStr() + " " + nowTimeStr(),
    timestampMs: now,
    senderId: currentUser.id,
    senderName: currentUser.name,
    senderRole: currentUser.role || "staff",
    text, urgent: isUrgent, photoUrl: uploadedUrl
  };
  inp.value = "";
  clearPendingChatPhoto();
  if (chatUrgentMode) toggleChatUrgentMode();
  DB.chatMessages.push(msg);
  markChatAsRead();
  saveDB();
  syncNativeBgConfig();
  renderChatMessages();
  await pushSingleRow("Chat_Messages", msg);
  setTimeout(() => pollChatFromGoogle(true), 1200);
}''',
        "chat urgent + photo",
    )

    s = replace_once(
        s,
        "window.onAndroidResume = function() {",
        '''window.onAndroidResume = function() {
  if (window.AndroidBridge && window.AndroidBridge.consumeLaunchScreen) {
    const ls = window.AndroidBridge.consumeLaunchScreen();
    if (ls && window.onAndroidNotificationTap) window.onAndroidNotificationTap(ls);
  }
  if (typeof syncNativeBgConfig === "function") syncNativeBgConfig();''',
        "onAndroidResume hook",
    )

    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    patch_build_gradle()
    patch_manifest()
    patch_boot_receiver()
    patch_main_activity()
    patch_index_html()
    print("v1.8.0 PATCH COMPLETE!")

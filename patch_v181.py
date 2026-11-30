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
    s = re.sub(r"versionCode\s+\d+", "versionCode 10", s)
    s = re.sub(r'versionName\s+"[^"]+"', 'versionName "1.8.1"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_main_activity():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'"1\.\d+\.\d+ \(Build \d+\)"', '"1.8.1 (Build 10)"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_bg_sync_service():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/BgSyncService.kt")
    s = open(p, encoding="utf-8").read()
    if 'optString("roomId"' in s:
        return
    s, n1 = re.subn(r'(handle(?:Incoming)?Chats)\(prefs, chats, myId, myName, inDnd, dndAllowUrgent\)', r'\1(prefs, chats, myId, myName, myRole, inDnd, dndAllowUrgent)', s, count=1)
    if n1 == 0:
        raise RuntimeError("BgSyncService call anchor not found")
    s, n2 = re.subn(r'(myName:\s*String,\s*)(inDnd:\s*Boolean)', r'\1myRole: String, \2', s, count=1)
    if n2 == 0:
        raise RuntimeError("BgSyncService sig anchor not found")
    s, n3 = re.subn(
        r'(if\s*\(isMine\)\s*continue|if\s*\(\(myId\.isNotBlank\(\) && sId == myId\) \|\| \(myName\.isNotBlank\(\) && sName == myName\)\)\s*continue)',
        r'\1\n            val rId = m.optString("roomId", "")\n            if (myRole != "admin") {\n                if (rId.isNotBlank() && myId.isNotBlank() && rId != myId) continue\n                if (rId.isBlank() && m.optString("senderRole", "") != "admin") continue\n            }',
        s,
        count=1,
    )
    if n3 == 0:
        raise RuntimeError("BgSyncService roomId filter anchor not found")
    open(p, "w", encoding="utf-8").write(s)

def patch_code_gs():
    p = os.path.join(ROOT, "server/Code.gs")
    if not os.path.exists(p):
        return
    s = open(p, encoding="utf-8").read()
    s = re.sub(
        r'Chat_Messages:\s*\[[^\]]*\]',
        'Chat_Messages: ["id", "createdAt", "timestampMs", "roomId", "roomName", "senderId", "senderName", "senderRole", "text", "urgent", "photoUrl"]',
        s,
    )
    open(p, "w", encoding="utf-8").write(s)

def patch_index_html():
    p = os.path.join(ROOT, "app/src/main/assets/www/index.html")
    s = open(p, encoding="utf-8").read()
    if "chatRoomBar" in s:
        return

    s = sub_once(
        s,
        r'\.chat-photo-preview-bar img \{[^\}]*\}',
        '''.chat-photo-preview-bar img { width: 46px; height: 46px; object-fit: cover; border-radius: 8px; }
  .chat-room-bar { display: flex; gap: 6px; overflow-x: auto; padding-bottom: 6px; margin-bottom: 8px; border-bottom: 1px solid var(--border); }
  .chat-room-chip { display: inline-flex; align-items: center; gap: 5px; padding: 6px 12px; border-radius: 999px; border: 1.5px solid #CBD5E1; background: #F8FAFC; color: #334155; font-size: 13px; font-weight: 800; white-space: nowrap; cursor: pointer; }
  .chat-room-chip.active { background: var(--primary); border-color: var(--primary); color: #FFFFFF; }
  .chat-room-chip .room-unread { background: #EF4444; color: #FFFFFF; font-size: 11px; font-weight: 900; padding: 1px 6px; border-radius: 999px; }''',
        "chat room CSS",
    )

    s = sub_once(
        s,
        r'<div id="chatMessagesBox" class="chat-box"></div>',
        '''<div id="chatRoomHeader" style="font-size:13px;font-weight:800;color:var(--primary);margin-bottom:6px;"></div>
    <div id="chatRoomBar" class="chat-room-bar" style="display:none;"></div>
    <div id="chatMessagesBox" class="chat-box"></div>''',
        "chatRoomBar HTML",
    )

    s = re.sub(r'Web Preview 1\.\d+\.\d+', 'Web Preview 1.8.1', s)

    s = sub_once(
        s,
        r'function openChatScreen\(\)\s*\{.*?(?=\s*async function pollChatFromGoogle)',
        '''let activeChatRoomId = "";

function getChatStaffUsers() {
  return (DB.users || []).filter(u => u.active && u.role !== "admin");
}

function getEffectiveChatRoomId() {
  if (!currentUser) return "";
  if (isAdmin()) {
    const staffs = getChatStaffUsers();
    if (!staffs.length) return "";
    if (!activeChatRoomId || !staffs.some(u => u.id === activeChatRoomId)) {
      activeChatRoomId = staffs[0].id;
    }
    return activeChatRoomId;
  }
  return currentUser.id;
}

function getMessageRoomId(m) {
  if (!m) return "";
  if (m.roomId) return String(m.roomId);
  if (m.senderRole !== "admin" && m.senderId) return String(m.senderId);
  return "";
}

function getChatRoomUnreadCount(roomId) {
  if (!currentUser || !roomId) return 0;
  const key = currentUser.id + "__" + roomId;
  const lastRead = (DB.chatLastReadByRoom && DB.chatLastReadByRoom[key])
    ? Number(DB.chatLastReadByRoom[key])
    : ((DB.chatLastReadByUser && DB.chatLastReadByUser[currentUser.id]) ? Number(DB.chatLastReadByUser[currentUser.id]) : 0);
  return (DB.chatMessages || []).filter(m => {
    if (getMessageRoomId(m) !== roomId) return false;
    if (m.senderId === currentUser.id) return false;
    return Number(m.timestampMs || 0) > lastRead;
  }).length;
}

function selectAdminChatRoom(roomId) {
  activeChatRoomId = roomId;
  markChatAsRead();
  renderChatRoomBar();
  renderChatMessages();
}

function renderChatRoomBar() {
  const header = document.getElementById("chatRoomHeader");
  const bar = document.getElementById("chatRoomBar");
  if (!header || !bar) return;
  if (!currentUser) {
    header.textContent = "🔒 로그인 후 1:1 톡방을 이용할 수 있습니다.";
    bar.style.display = "none";
    return;
  }
  if (isAdmin()) {
    const staffs = getChatStaffUsers();
    const curRoom = getEffectiveChatRoomId();
    const curStaff = staffs.find(u => u.id === curRoom);
    header.textContent = curStaff
      ? `🔒 1:1 전용 대화방 · ${curStaff.name} 근무자님과의 대화`
      : "등록된 근무자가 없습니다. 관리자 설정에서 근무자를 추가해 주세요.";
    bar.style.display = staffs.length ? "flex" : "none";
    bar.innerHTML = staffs.map(u => {
      const unread = getChatRoomUnreadCount(u.id);
      const isAct = u.id === curRoom;
      return `<button type="button" class="chat-room-chip ${isAct ? "active" : ""}" onclick="selectAdminChatRoom('${esc(u.id)}')">
        <span>👤 ${esc(u.name)}</span>
        ${unread > 0 ? `<span class="room-unread">${unread > 99 ? "99+" : unread}</span>` : ""}
      </button>`;
    }).join("");
  } else {
    header.textContent = `🔒 관리자와의 1:1 전용 톡방 (${currentUser.name}님 전용 · 타 근무자 비공개)`;
    bar.style.display = "none";
  }
}

function openChatScreen() {
  pruneLocalChatMessages();
  getEffectiveChatRoomId();
  markChatAsRead();
  renderChatRoomBar();
  renderChatMessages();
  pollChatFromGoogle(true);
  stopChatPolling();
  chatPollTimerId = setInterval(function() {
    if (currentScreen === "chat") pollChatFromGoogle(true);
  }, 5000);
}

function stopChatPolling() {
  if (chatPollTimerId) {
    clearInterval(chatPollTimerId);
    chatPollTimerId = null;
  }
}

function markChatAsRead() {
  if (!currentUser) return;
  const roomId = getEffectiveChatRoomId();
  if (!DB.chatLastReadByUser) DB.chatLastReadByUser = {};
  if (!DB.chatLastReadByRoom) DB.chatLastReadByRoom = {};
  const now = Date.now();
  if (roomId) DB.chatLastReadByRoom[currentUser.id + "__" + roomId] = now;
  if (!isAdmin()) DB.chatLastReadByUser[currentUser.id] = now;
  saveDB();
  updateChatBadge();
}

function updateChatBadge() {
  const badge = document.getElementById("badgeChat");
  if (!badge) return;
  pruneLocalChatMessages();
  if (!currentUser) {
    badge.style.display = "none";
    return;
  }
  let unread = 0;
  if (isAdmin()) {
    getChatStaffUsers().forEach(u => { unread += getChatRoomUnreadCount(u.id); });
  } else {
    unread = getChatRoomUnreadCount(currentUser.id);
  }
  badge.style.display = unread > 0 ? "inline-block" : "none";
  badge.textContent = unread > 99 ? "99+" : String(unread);
  if (currentScreen === "chat") renderChatRoomBar();
}

let chatUrgentMode = false;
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
  renderChatRoomBar();
  const box = document.getElementById("chatMessagesBox");
  if (!box) return;
  const roomId = getEffectiveChatRoomId();
  if (!roomId) {
    box.innerHTML = "<div style='text-align:center;color:#64748B;padding:28px 10px;font-size:13px;'>대화할 대상을 먼저 선택해 주세요.</div>";
    return;
  }
  const msgs = (DB.chatMessages || [])
    .filter(m => getMessageRoomId(m) === roomId)
    .sort((a, b) => Number(a.timestampMs || 0) - Number(b.timestampMs || 0));
  if (!msgs.length) {
    box.innerHTML = "<div style='text-align:center;color:#64748B;padding:28px 10px;font-size:13px;'>이 1:1 대화방에 아직 메시지가 없습니다. 첫 메시지를 보내 보세요!</div>";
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
  const roomId = getEffectiveChatRoomId();
  if (!roomId) return notify("대화할 근무자를 먼저 선택해 주세요.");
  const targetUser = (DB.users || []).find(u => u.id === roomId);
  const roomName = targetUser ? targetUser.name : currentUser.name;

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
    roomId: roomId,
    roomName: roomName,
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
        "1:1 chat logic",
    )

    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    patch_build_gradle()
    patch_main_activity()
    patch_bg_sync_service()
    patch_code_gs()
    patch_index_html()
    print("v1.8.1 1:1 CHAT PATCH COMPLETE!")

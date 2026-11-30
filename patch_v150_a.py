import re
from pathlib import Path

DST = Path(".")
gp = DST / "app" / "build.gradle"
gt = gp.read_text(encoding="utf-8")
if "versionCode 6" in gt:
    print("Already v1.5.0")
    raise SystemExit(0)
gp.write_text(gt.replace("versionCode 5", "versionCode 6").replace('versionName "1.4.0"', 'versionName "1.5.0"'), encoding="utf-8")

kp = DST / "app" / "src" / "main" / "java" / "com" / "cvs" / "stafflauncher" / "MainActivity.kt"
kt = kp.read_text(encoding="utf-8")
if "import android.content.ContentValues" not in kt:
    kt = kt.replace("import android.content.Context", "import android.content.ContentValues\nimport android.content.Context", 1)
if "import android.os.Environment" not in kt:
    kt = kt.replace("import android.os.Bundle", "import android.os.Bundle\nimport android.os.Environment", 1)
old_toast = "        @JavascriptInterface\n        fun showToast(msg: String) {"
new_backup = (
    "        @JavascriptInterface\n"
    "        fun saveBackupJson(fileName: String, jsonContent: String): String {\n"
    "            return try {\n"
    "                val safeName = fileName.replace(Regex(\"[^a-zA-Z0-9가-힣._-]\"), \"_\").ifBlank { \"cvs_backup_${System.currentTimeMillis()}.json\" }\n"
    "                val bytes = jsonContent.toByteArray(Charsets.UTF_8)\n"
    "                val internalDir = File(filesDir, \"backups\").apply { mkdirs() }\n"
    "                File(internalDir, safeName).writeBytes(bytes)\n"
    "                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {\n"
    "                    val values = ContentValues().apply {\n"
    "                        put(MediaStore.Downloads.DISPLAY_NAME, safeName)\n"
    "                        put(MediaStore.Downloads.MIME_TYPE, \"application/json\")\n"
    "                        put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)\n"
    "                    }\n"
    "                    val uri = contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)\n"
    "                    if (uri != null) { contentResolver.openOutputStream(uri)?.use { it.write(bytes) }; return \"Downloads/$safeName\" }\n"
    "                }\n"
    "                val dlDir = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS) ?: internalDir\n"
    "                val outFile = File(dlDir, safeName); outFile.writeBytes(bytes); outFile.absolutePath\n"
    "            } catch (_: Exception) { \"\" }\n"
    "        }\n\n" + old_toast
)
assert old_toast in kt
kp.write_text(kt.replace(old_toast, new_backup, 1).replace('"1.4.0 (Build 5)"', '"1.5.0 (Build 6)"'), encoding="utf-8")

hp = DST / "app" / "src" / "main" / "assets" / "www" / "index.html"
h = hp.read_text(encoding="utf-8")
h = h.replace('<span id="topSyncBadge" class="badge">로컬모드</span>', '<span id="topCoWorkBadge" class="badge badge-info" style="display:none;">동시근무</span><span id="topSyncBadge" class="badge">로컬모드</span>', 1)
h = h.replace('<button class="btn-sm" onclick="openLoginModal()">근무자 전환</button>', '<div style="display:flex;gap:5px;flex-shrink:0;"><button class="btn-sm" onclick="openLoginModal()">전환·로그인</button><button id="topLogoutBtn" class="btn-sm" style="display:none;background:rgba(220,38,38,0.85);" onclick="doLogoutOnly()">로그아웃</button></div>', 1)
h = h.replace('<div class="card" id="attCurrentStatusCard" style="background:#F0FDF4;border-color:#86EFAC;display:none;"></div>', '<div class="card" id="attCoWorkCard" style="background:#EFF6FF;border-color:#93C5FD;display:none;"></div>\n  <div class="card" id="attCurrentStatusCard" style="background:#F0FDF4;border-color:#86EFAC;display:none;"></div>', 1)
h = h.replace('<h3 style="margin-top:0;">근무자 선택 &amp; PIN 로그인</h3>', '<h3 style="margin-top:0;">근무자 선택 &amp; PIN 로그인 (동시근무 지원)</h3><div id="loginActiveWorkersBox" style="display:none;background:#EFF6FF;border:1px solid #BFDBFE;border-radius:8px;padding:8px 10px;margin-bottom:10px;font-size:12.5px;"></div>', 1)
h = h.replace('<button class="btn" onclick="submitLogin()">로그인</button>\n    </div>', '<button class="btn" onclick="submitLogin()">로그인</button></div><button id="loginLogoutBtn" class="btn btn-danger" style="display:none;width:100%;margin-top:8px;" onclick="doLogoutOnly()">🚪 현재 계정 로그아웃 (출근 상태 유지)</button>', 1)
h = h.replace('lastAutoCleanupDate: ""\n  },', 'lastAutoCleanupDate: "",\n    maxPhotosPerTask: 3\n  },', 1)

multi_helpers = (
    'function getMaxPhotosPerTask() { const n = Number((DB.settings || DEFAULT_DB.settings).maxPhotosPerTask); return (n >= 1 && n <= 10) ? n : 3; }\n'
    'function getLogPhotoEntries(log) { if (!log) return []; const urls = String(log.photoUrl || "").split("|").map(s => s.trim()).filter(Boolean); const locals = Array.isArray(log.localPhotoUris) && log.localPhotoUris.length ? log.localPhotoUris.filter(Boolean) : (log.localPhotoUri ? String(log.localPhotoUri).split("|").map(s => s.trim()).filter(Boolean) : []); const len = Math.max(urls.length, locals.length); const entries = []; for (let i = 0; i < len; i++) { const raw = urls[i] || locals[i] || ""; const local = locals[i] || ""; const http = (urls[i] && urls[i].startsWith("http")) ? urls[i] : ""; if (raw || local) entries.push({ display: normalizeDisplayPhotoUrl(local || http || raw, 1000), raw: http || raw || local, fallback: (local && http) ? normalizeDisplayPhotoUrl(http, 1000) : "" }); } return entries; }\n'
    'function saveMaxPhotosSetting() { if (!isAdmin()) return; const val = Number(document.getElementById("adminMaxPhotosSelect").value) || 3; DB.settings.maxPhotosPerTask = Math.min(10, Math.max(1, val)); saveDB(); renderAdmin(); if (currentScreen === "checklist") renderChecklist(); notify(`업무당 최대 사진 등록 장수가 ${DB.settings.maxPhotosPerTask}장으로 설정되었습니다.`); }\n'
    'function closePhotoViewer() {'
)
h = h.replace('function closePhotoViewer() {', multi_helpers, 1)

h, n1 = re.subn(
    r'function openLoginModal\(\) \{[\s\S]*?document\.getElementById\("loginModal"\)\.classList\.add\("open"\);\n\}',
    'function getAllActiveShiftRecords() { return (DB.attendance || []).filter(a => !a.clockOut); }\n'
    'function selectLoginUserQuick(userId) { const sel = document.getElementById("loginUserSelect"); if (sel) sel.value = userId; const p = document.getElementById("loginPinInput"); if (p) p.focus(); }\n'
    'function doLogoutOnly() { if (!currentUser) return openLoginModal(); const prevName = currentUser.name; const stillWorking = Boolean(getActiveShiftRecord()); currentUser = null; if (currentScreen === "admin" || currentScreen === "apps") currentScreen = "home"; refreshAdminVisibility(); updateHomeBadges(); if (currentScreen === "attendance") renderAttendanceScreen(); if (currentScreen === "sync") renderSyncScreen(); openLoginModal(); notify(stillWorking ? `${prevName}님 로그아웃 (동시근무 출근 상태는 유지됩니다)` : `${prevName}님 로그아웃되었습니다.`); }\n'
    'function openLoginModal() { const sel = document.getElementById("loginUserSelect"); sel.innerHTML = DB.users.filter(u => u.active).map(u => `<option value="${esc(u.id)}">${esc(u.name)} (${u.role === "admin" ? "관리자" : esc(u.defaultShift)})</option>`).join(""); if (currentUser && DB.users.some(u => u.id === currentUser.id && u.active)) sel.value = currentUser.id; const aw = getAllActiveShiftRecords(); const box = document.getElementById("loginActiveWorkersBox"); if (box) { if (aw.length > 0) { box.style.display = "block"; box.innerHTML = `<div style="font-weight:700;color:#1E40AF;margin-bottom:5px;">👥 현재 출근(동시근무) 중 · ${aw.length}명 (터치해 빠른 선택)</div><div style="display:flex;gap:5px;flex-wrap:wrap;">` + aw.map(a => { const m = DB.users.find(u => u.name === a.workerName && u.active); return `<button type="button" class="btn-xs" style="background:#fff;border:1px solid #93C5FD;color:#1E3A8A;" ${m ? `onclick="selectLoginUserQuick(\'${esc(m.id)}\')"` : ""}>🟢 ${esc(a.workerName)} (${esc(a.clockIn)}~)</button>`; }).join("") + `</div>`; } else { box.style.display = "none"; box.innerHTML = ""; } } document.getElementById("loginPinInput").value = ""; document.getElementById("loginCancelBtn").style.display = currentUser ? "block" : "none"; const lb = document.getElementById("loginLogoutBtn"); if (lb) lb.style.display = currentUser ? "block" : "none"; document.getElementById("loginModal").classList.add("open"); }',
    h, count=1
)
assert n1 == 1
h = h.replace('  } else {\n    workBadge.textContent = "미출근";\n    workBadge.className = "badge";\n  }\n}', '  } else { workBadge.textContent = "미출근"; workBadge.className = "badge"; }\n  const allA = getAllActiveShiftRecords(); const cb = document.getElementById("topCoWorkBadge"); if (cb) { if (allA.length >= 2) { cb.style.display = "inline-block"; cb.textContent = "동시근무 " + allA.length + "명"; } else { cb.style.display = "none"; } }\n  const tl = document.getElementById("topLogoutBtn"); if (tl) tl.style.display = currentUser ? "inline-flex" : "none";\n}', 1)
h = h.replace('  const activeShift = getActiveShiftRecord();\n  const statusCard = document.getElementById("attCurrentStatusCard");', '  const allA = getAllActiveShiftRecords(); const coCard = document.getElementById("attCoWorkCard"); if (coCard) { if (allA.length > 0) { coCard.style.display = "block"; coCard.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;"><strong style="color:#1E40AF;">👥 현재 동시근무(출근) 현황 · ${allA.length}명</strong><button class="btn-xs primary" onclick="openLoginModal()">🔄 다른 근무자 로그인</button></div><div style="display:flex;flex-direction:column;gap:5px;">${allA.map(a => `<div style="display:flex;justify-content:space-between;align-items:center;background:#fff;padding:7px 10px;border-radius:8px;border:1px solid #BFDBFE;font-size:13px;"><div><strong>🟢 ${esc(a.workerName)}</strong> <span class="badge">${esc(a.type)}</span></div><div style="color:var(--muted);">${esc(a.clockIn)} 출근${a.rawClockIn && a.rawClockIn !== a.clockIn ? ` (실제 ${esc(a.rawClockIn)})` : ""}</div></div>`).join("")}</div>`; } else { coCard.style.display = "none"; } }\n  const activeShift = getActiveShiftRecord();\n  const statusCard = document.getElementById("attCurrentStatusCard");', 1)

hp.write_text(h, encoding="utf-8")
print("Part A applied!")

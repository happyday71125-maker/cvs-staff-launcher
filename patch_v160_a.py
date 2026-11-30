import re
from pathlib import Path

DST = Path(".")
gp = DST / "app" / "build.gradle"
gt = gp.read_text(encoding="utf-8")
if "versionCode 7" in gt:
    print("Already v1.6.0")
    raise SystemExit(0)
gp.write_text(gt.replace("versionCode 6", "versionCode 7").replace('versionName "1.5.0"', 'versionName "1.6.0"'), encoding="utf-8")

kp = DST / "app" / "src" / "main" / "java" / "com" / "cvs" / "stafflauncher" / "MainActivity.kt"
kt = kp.read_text(encoding="utf-8")
old_sj = "        @JavascriptInterface\n        fun saveBackupJson("
csv_m = (
    "        @JavascriptInterface\n"
    "        fun saveCsvFile(fileName: String, csvContent: String): String {\n"
    "            return try {\n"
    "                val safeName = fileName.replace(Regex(\"[^a-zA-Z0-9가-힣._-]\"), \"_\").ifBlank { \"cvs_records_${System.currentTimeMillis()}.csv\" }\n"
    "                val bytes = (\"\\uFEFF\" + csvContent).toByteArray(Charsets.UTF_8)\n"
    "                val internalDir = File(filesDir, \"exports\").apply { mkdirs() }\n"
    "                File(internalDir, safeName).writeBytes(bytes)\n"
    "                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {\n"
    "                    val values = ContentValues().apply {\n"
    "                        put(MediaStore.Downloads.DISPLAY_NAME, safeName)\n"
    "                        put(MediaStore.Downloads.MIME_TYPE, \"text/csv\")\n"
    "                        put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)\n"
    "                    }\n"
    "                    val uri = contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)\n"
    "                    if (uri != null) { contentResolver.openOutputStream(uri)?.use { it.write(bytes) }; return \"Downloads/$safeName\" }\n"
    "                }\n"
    "                val dlDir = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS) ?: internalDir\n"
    "                val outFile = File(dlDir, safeName); outFile.writeBytes(bytes); outFile.absolutePath\n"
    "            } catch (_: Exception) { \"\" }\n"
    "        }\n\n"
)
assert old_sj in kt
kp.write_text(kt.replace(old_sj, csv_m + old_sj, 1).replace('"1.5.0 (Build 6)"', '"1.6.0 (Build 7)"'), encoding="utf-8")

hp = DST / "app" / "src" / "main" / "assets" / "www" / "index.html"
h = hp.read_text(encoding="utf-8")

extra_css = (
    ".photo-item-wrap { position: relative; }\n"
    "  .photo-del-btn { position: absolute; top: 6px; right: 6px; background: rgba(220,38,38,0.92); color: #fff; border: none; border-radius: 999px; width: 26px; height: 26px; font-size: 13px; font-weight: 800; cursor: pointer; display: flex; align-items: center; justify-content: center; }\n"
    "  .overdue-banner { display: none; background: #FEF2F2; border: 1.5px solid #EF4444; color: #991B1B; border-radius: 10px; padding: 10px 12px; margin-bottom: 10px; font-size: 13px; font-weight: 700; cursor: pointer; }\n"
    "  .edited-tag { font-size: 11px; color: #B45309; background: #FEF3C7; padding: 1px 6px; border-radius: 999px; display: inline-block; margin-top: 3px; }\n"
    "  td[rowspan] { vertical-align: middle; background: #F8FAFC; font-weight: 700; }\n"
    "  .photo-tap-hint {"
)
assert ".photo-tap-hint {" in h
h = h.replace(".photo-tap-hint {", extra_css, 1)
h = h.replace('<div class="launcher-grid">', '<div id="overdueShiftBanner" class="overdue-banner" onclick="go(\'attendance\')"></div>\n  <div class="launcher-grid">', 1)
h = h.replace('<div class="tile" onclick="go(\'sync\')">', '<div class="tile" onclick="go(\'expiry\')"><span class="tile-badge" id="badgeExpiry" style="display:none;">0</span><div class="tile-icon">🗑️</div><div class="tile-title">폐기 · 유통기한</div><div class="tile-sub">D-day · TTS 자동알림</div></div>\n    <div class="tile" onclick="go(\'sync\')">', 1)
h = h.replace('<div class="card" id="attCoWorkCard"', '<div id="attOverdueBanner" class="overdue-banner"></div>\n  <div class="card" id="attCoWorkCard"', 1)
h = h.replace('<button class="btn btn-accent" onclick="printRecords()">🖨️ PDF/인쇄</button>', '<button class="btn" onclick="exportRecordsCsv()">📥 엑셀(CSV)</button>\n      <button class="btn btn-accent" onclick="printRecords()">🖨️ PDF/인쇄</button>', 1)

exp_html = (
    '<section id="screen-expiry" class="screen">\n'
    '  <div class="page-header"><h2 class="page-title">🗑️ 폐기 · 유통기한 관리</h2><button class="btn btn-gray" onclick="go(\'home\')">홈으로</button></div>\n'
    '  <div class="card"><h3 style="margin-top:0;">➕ 폐기 예정 상품 등록 (근무자 · 관리자 모두 등록 가능)</h3>'
    '<div class="row"><div><label>상품명</label><input id="expProdName" class="input" placeholder="예: 참치마요 삼각김밥" /></div><div><label>분류</label><select id="expCategory"><option value="도시락·삼각김밥">도시락·삼각김밥</option><option value="유제품·음료">유제품·음료</option><option value="즉석조리·치킨">즉석조리·치킨</option><option value="빵·디저트">빵·디저트</option><option value="기타">기타</option></select></div></div>'
    '<div class="row"><div><label>폐기 날짜</label><input id="expDate" type="date" class="input" /></div><div><label>폐기 시각</label><input id="expTime" type="time" class="input" value="23:30" /></div></div>'
    '<label>메모 (수량·위치 등)</label><input id="expMemo" class="input" placeholder="예: 2개 · 신선식품 2단 좌측" />'
    '<div style="display:flex;gap:14px;flex-wrap:wrap;margin:4px 0 10px;font-size:13.5px;"><label style="display:flex;align-items:center;gap:6px;margin:0;"><input type="checkbox" id="expTts30" checked style="width:17px;height:17px;" /> 🔊 30분 전 TTS 알림</label><label style="display:flex;align-items:center;gap:6px;margin:0;"><input type="checkbox" id="expTts10" checked style="width:17px;height:17px;" /> 🔊 10분 전 TTS 알림</label></div>'
    '<button class="btn" style="width:100%;" onclick="addExpiryItem()">폐기 예정 등록</button></div>\n'
    '  <div class="card"><h3 style="margin-top:0;">📋 폐기 예정 목록 (작성자 표시 · 수정/삭제는 관리자 전용)</h3><div id="expiryListBox"></div></div>\n'
    '</section>\n'
)
h = h.replace('<!-- 7. 구글 드라이브 & 스프레드시트 연동 -->', exp_html + '<!-- 7. 구글 드라이브 & 스프레드시트 연동 -->', 1)

pin_modal = '<div class="modal-bg" id="adminPinConfirmModal"><div class="modal"><h3 id="adminPinConfirmTitle" style="margin-top:0;color:var(--danger);">🔐 관리자 비밀번호 확인</h3><p id="adminPinConfirmDesc" style="font-size:13px;color:var(--muted);margin-top:0;">실수 방지를 위해 관리자 PIN을 한 번 더 입력해 주세요.</p><input id="adminPinConfirmInput" type="password" inputmode="numeric" maxlength="8" class="input" placeholder="관리자 PIN 입력" onkeydown="if(event.key===\'Enter\') submitAdminPinConfirm();" /><div class="row"><button class="btn btn-gray" onclick="closeAdminPinConfirm()">취소</button><button class="btn btn-danger" onclick="submitAdminPinConfirm()">확인</button></div></div></div>\n'
h = h.replace('<div class="photo-viewer-bg" id="photoViewerModal"', pin_modal + '<div class="photo-viewer-bg" id="photoViewerModal"', 1)

h = h.replace('maxPhotosPerTask: 3\n  },', 'maxPhotosPerTask: 3,\n    shiftCategories: ["오픈", "미들", "야간"]\n  },', 1)
h = h.replace('  handover: [', '  expiryItems: [],\n  handover: [', 1)
h = h.replace('if (!Array.isArray(merged.cashLogs)) merged.cashLogs = [];', 'if (!Array.isArray(merged.cashLogs)) merged.cashLogs = [];\n    if (!Array.isArray(merged.expiryItems)) merged.expiryItems = [];\n    if (!Array.isArray(merged.settings.shiftCategories) || !merged.settings.shiftCategories.length) merged.settings.shiftCategories = ["오픈", "미들", "야간"];', 1)
h = h.replace('let currentShiftFilter = "공통";', 'let currentShiftFilter = "오픈";\nlet pendingAdminPinCallback = null;', 1)
h = h.replace('if (screenName === "checklist") renderChecklist();', 'if (screenName === "checklist") { renderShiftTabs(); renderChecklist(); }\n  if (screenName === "expiry") renderExpiryScreen();', 1)

hp.write_text(h, encoding="utf-8")
print("v1.6.0 Part A applied!")

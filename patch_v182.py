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
    s = re.sub(r"versionCode\s+\d+", "versionCode 11", s)
    s = re.sub(r'versionName\s+"[^"]+"', 'versionName "1.8.2"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_main_activity():
    p = os.path.join(ROOT, "app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'"1\.\d+\.\d+ \(Build \d+\)"', '"1.8.2 (Build 11)"', s)
    open(p, "w", encoding="utf-8").write(s)

def patch_index_html():
    p = os.path.join(ROOT, "app/src/main/assets/www/index.html")
    s = open(p, encoding="utf-8").read()
    if "deleteUserPermanently" in s:
        return

    s = re.sub(r'Web Preview 1\.\d+\.\d+', 'Web Preview 1.8.2', s)

    m = re.search(r'function toggleUserActive\(id\)\s*\{.*?\n\}', s, re.S)
    if not m:
        raise RuntimeError("Anchor not found for [toggleUserActive]")
    del_fn = '''

function deleteUserPermanently(id) {
  if (!isAdmin()) return;
  const u = DB.users.find(x => x.id === id);
  if (!u) return;
  if (u.id === "u_admin") return notify("기본 관리자 계정은 삭제할 수 없습니다.");
  if (currentUser && currentUser.id === u.id) return notify("현재 로그인 중인 계정은 삭제할 수 없습니다.");
  openEditorModal("근무자 계정 영구 삭제 확인", `
    <div style="background:#FEF2F2;border:1px solid #FCA5A5;border-radius:10px;padding:10px;font-size:13px;color:#991B1B;margin-bottom:10px;">
      <strong>⚠️ ${esc(u.name)}</strong> 근무자 계정을 영구 삭제합니다.<br>
      <span style="color:#475569;">기존 출퇴근·업무 체크 기록은 그대로 보존되며, 근무자 목록과 구글 시트(Users)에서만 삭제됩니다.</span>
    </div>
    <label>관리자 비밀번호(PIN) 확인</label>
    <input type="password" inputmode="numeric" id="delUserAdminPin" class="input" placeholder="관리자 PIN 입력" />
  `, function() {
    const pin = (document.getElementById("delUserAdminPin").value || "").trim();
    if (!verifyAdminPin(pin)) return notify("관리자 비밀번호가 일치하지 않습니다.");
    DB.users = DB.users.filter(x => x.id !== id);
    if (DB.userHomeLayouts && DB.userHomeLayouts[id]) delete DB.userHomeLayouts[id];
    saveDB();
    closeEditorModal();
    syncTableToGoogle("Users", DB.users).catch(() => {});
    updateChatBadge();
    renderAdmin();
    notify(u.name + " 근무자 계정이 영구 삭제되었습니다.");
  });
}'''
    s = s[:m.end()] + del_fn + s[m.end():]

    s = sub_once(
        s,
        r'(\$\{u\.id !== \'u_admin\' \? `<button class="btn-xs danger" onclick="toggleUserActive\(\'\$\{esc\(u\.id\)\}\'\)">\$\{u\.active \? \'숨김\' : \'복구\'\}</button>` : \'\'\})',
        r'''${u.id !== 'u_admin' ? `<button class="btn-xs" onclick="toggleUserActive('${esc(u.id)}')">${u.active ? '숨김' : '복구'}</button><button class="btn-xs danger" onclick="deleteUserPermanently('${esc(u.id)}')">🗑️ 삭제</button>` : ''}''',
        "admin users delete button",
    )

    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    patch_build_gradle()
    patch_main_activity()
    patch_index_html()
    print("v1.8.2 WORKER DELETE PATCH COMPLETE!")

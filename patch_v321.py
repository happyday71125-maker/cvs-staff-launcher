import os, sys, re

root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")

# 1. Bump versionCode 40 / versionName "3.2.1"
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 40", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.2.1"', g)
open(gp, "w", encoding="utf-8").write(g)

# 2. Patch index.html with photo & per-photo memo editor inside openHandoverEditor()
h = open(hp, encoding="utf-8").read()

V321_SNIPPET = r"""<script id="v321-script">
(function(){
  window._editingHandoverPhotos = [];

  window.renderEditHandoverPhotos = function(){
    const box = document.getElementById("edHoPhotoList");
    if (!box) return;
    const arr = window._editingHandoverPhotos || [];
    if (!arr.length) {
      box.innerHTML = '<div style="font-size:12px;color:#64748B;padding:4px 0;">첨부된 사진이 없습니다.</div>';
      return;
    }
    box.innerHTML = arr.map((it, idx) => {
      const disp = typeof normalizeDisplayPhotoUrl === "function" ? normalizeDisplayPhotoUrl(it.url, 400) : it.url;
      return `<div class="ho-pending-card">
        <img class="ho-pending-thumb" src="${esc(disp)}" referrerpolicy="no-referrer" onclick="openPhotoViewer('${esc(it.url).replace(/'/g,"\\'")}','첨부 사진 ${idx+1}')" />
        <input type="text" class="ho-pending-memo" value="${esc(it.memo || '')}" placeholder="사진 ${idx+1} 메모 입력 (선택)" oninput="updateEditHandoverPhotoMemo(${idx}, this.value)" />
        <button type="button" class="ho-pending-del" title="사진 삭제" onclick="removeEditHandoverPhoto(${idx})">×</button>
      </div>`;
    }).join("");
  };
  window.updateEditHandoverPhotoMemo = function(idx, val){
    if (window._editingHandoverPhotos && window._editingHandoverPhotos[idx]) {
      window._editingHandoverPhotos[idx].memo = val;
    }
  };
  window.removeEditHandoverPhoto = function(idx){
    if (window._editingHandoverPhotos) {
      window._editingHandoverPhotos.splice(idx, 1);
      renderEditHandoverPhotos();
    }
  };
  window.onEditHandoverPhotoPick = function(ev){
    const files = ev.target && ev.target.files ? Array.from(ev.target.files) : [];
    if (!files.length) return;
    if ((window._editingHandoverPhotos || []).length >= 5) {
      notify("사진은 한 공지당 최대 5장까지 첨부할 수 있습니다.");
      ev.target.value = "";
      return;
    }
    notify("사진 업로드 중...");
    const remain = 5 - (window._editingHandoverPhotos || []).length;
    files.slice(0, remain).forEach(f => {
      compressImageFile(f, 960, 0.75, async b64 => {
        const url = await uploadMiscPhotoToDrive(b64, "handover");
        window._editingHandoverPhotos.push({ url, memo: "" });
        renderEditHandoverPhotos();
        notify("사진이 추가되었습니다.");
      });
    });
    ev.target.value = "";
  };

  window.openHandoverEditor = function(id){
    const item = DB.handover.find(h => h.id === id);
    if (!item) return;
    if (!isAdmin() && !(currentUser && item.author === currentUser.name)) {
      return notify("작성자 본인 또는 관리자만 수정할 수 있습니다.");
    }
    const curTarget = String(item.targetWorker || "ALL").trim();
    const curDate = item.targetDate || todayStr();
    const staffOpts = (DB.users || []).filter(u => u.active && u.role !== "admin")
      .map(u => `<option value="${esc(u.name)}" ${curTarget === u.name ? "selected" : ""}>${esc(u.name)}</option>`).join("");
    const multiOpt = curTarget.startsWith("일부:")
      ? `<option value="${esc(curTarget)}" selected>${esc(curTarget)}</option>`
      : "";
    window._editingHandoverPhotos = typeof parseHandoverPhotos === "function" ? parseHandoverPhotos(item.photoUrl) : [];

    openEditorModal("전달사항 수정", `
      <div class="row">
        <div>
          <label>전달 대상</label>
          <select id="edHoTarget" class="input">
            <option value="ALL" ${curTarget === "ALL" ? "selected" : ""}>전체 공통</option>
            <option value="관리자" ${curTarget === "관리자" ? "selected" : ""}>관리자</option>
            ${multiOpt}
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
      <div style="margin:10px 0 6px;display:flex;justify-content:space-between;align-items:center;gap:8px;">
        <label style="margin:0;">첨부 사진 · 사진별 메모 (최대 5장)</label>
        <input type="file" id="edHoPhotoInput" accept="image/*" multiple style="display:none;" onchange="onEditHandoverPhotoPick(event)" />
        <button type="button" class="btn-xs primary" onclick="document.getElementById('edHoPhotoInput').click()">+ 사진 추가</button>
      </div>
      <div id="edHoPhotoList" class="ho-pending-list" style="margin-bottom:10px;"></div>
      <label style="display:flex;align-items:center;gap:8px;">
        <input type="checkbox" id="edHoResetConfirm" /> 미확인 상태로 되돌리기 (대상자에게 브리핑 다시 띄움)
      </label>
    `, function(){
      const c = document.getElementById("edHoContent").value.trim();
      const photoStr = typeof serializeHandoverPhotos === "function" ? serializeHandoverPhotos(window._editingHandoverPhotos || []) : (item.photoUrl || "");
      if (!c && !photoStr) return notify("내용 또는 사진을 입력해 주세요.");
      item.targetWorker = document.getElementById("edHoTarget").value || "ALL";
      item.targetDate = document.getElementById("edHoDate").value || "";
      item.content = c || "(사진 첨부)";
      item.photoUrl = photoStr;
      if (document.getElementById("edHoResetConfirm").checked) item.confirmedBy = "";
      saveDB();
      syncTableToGoogle("Handover", DB.handover).catch(() => {});
      closeEditorModal();
      updateHomeBadges();
      renderHandover();
      notify("전달사항이 수정되었습니다.");
    });
    setTimeout(renderEditHandoverPhotos, 10);
  };
})();
</script>"""

if 'id="v321-script"' not in h:
    h = h.replace("</body>", V321_SNIPPET + "\n</body>", 1)

open(hp, "w", encoding="utf-8").write(h)
print("v3.2.1 patch applied successfully.")

import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 30',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.7.0"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:45]))

# 1. 하단 독: 시재점검 -> 폐기·기한
s=rp(s,'<button class="dock-btn" id="dock-cash" onclick="go(\'cash\')">\n    <span class="dock-ico">💰</span><span>시재점검</span>\n  </button>','<button class="dock-btn" id="dock-expiry" onclick="go(\'expiry\')">\n    <span class="dock-ico"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg></span><span>폐기·기한</span>\n  </button>')

# 2. 로그인 후 항상 홈 화면 유지
s=rp(s,'  refreshAdminVisibility();\n  updateHomeBadges();\n  go(currentScreen);','  currentScreen = "home";\n  refreshAdminVisibility();\n  updateHomeBadges();\n  go("home");')

# 3. 소모품 항목 수정 버튼은 편집모드와 무관하게 관리자에게 항상 표시
s=s.replace('body.admin-view-clean #editSuppliesBtn,\n','')

css270='''<style id="sevModernV270">
.sup-edit-row { display:flex; align-items:center; gap:6px; margin-bottom:6px; }
.sup-edit-row input { flex:1; margin:0!important; padding:8px 10px!important; border-radius:10px!important; border:1px solid #CBD5E1!important; font-size:14px!important; font-weight:700!important; }
.sup-del-btn { border:none; background:#FDECEC; color:#EE2526; font-weight:800; font-size:12.5px; padding:8px 10px; border-radius:10px; cursor:pointer; white-space:nowrap; }
.sev-btn-svg { width:15px; height:15px; stroke:currentColor; stroke-width:2.2; fill:none; stroke-linecap:round; stroke-linejoin:round; vertical-align:-2.5px; margin-right:5px; flex-shrink:0; }
</style>'''

js270='''<script id="sevModernV270Js">
(function(){
  try {
    const BOX_SVG = '<svg class="sev-btn-svg" viewBox="0 0 24 24"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>';
    const EDIT_SVG = '<svg class="sev-btn-svg" viewBox="0 0 24 24"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>';

    /* 1. 근무자 설정에서 Apps Script 주소 카드 숨김 (관리자 전용) */
    function guardGasUrlVisibility(){
      const ad = typeof isAdmin === "function" && isAdmin();
      const inp = document.getElementById("gasUrlInput");
      if (inp) {
        const card = inp.closest(".card");
        if (card) card.style.display = ad ? "" : "none";
      }
      const sc = document.getElementById("screen-sync");
      if (sc) {
        let note = document.getElementById("staffSyncGuardNote");
        if (!note) {
          note = document.createElement("div");
          note.id = "staffSyncGuardNote";
          note.className = "card";
          note.style.cssText = "background:#F8FAFC;color:#4E5968;font-size:13px;font-weight:700;";
          note.textContent = "구글 시트·앱스 스크립트 연동 주소는 관리자 계정에서만 조회 및 변경할 수 있습니다.";
          sc.appendChild(note);
        }
        note.style.display = ad ? "none" : "block";
      }
    }

    /* 2. 소모품 원터치 버튼: 벡터 아이콘 통일 + 항목별 추가/수정/삭제 모달 */
    window.renderQuickSupplies = function(){
      const g = document.getElementById("quickSuppliesGrid"), eb = document.getElementById("editSuppliesBtn");
      const ad = typeof isAdmin === "function" && isAdmin();
      if (eb) {
        eb.style.display = ad ? "inline-flex" : "none";
        eb.style.alignItems = "center";
        eb.innerHTML = EDIT_SVG + "추가·수정·삭제";
      }
      const rs = document.getElementById("hoRemindMinSel");
      if (rs) { rs.style.display = ad ? "inline-block" : "none"; if (typeof getHandoverRemindMin === "function") rs.value = String(getHandoverRemindMin()); }
      if (!g) return;
      g.innerHTML = getQuickSupplies().map(label => {
        const clean = String(label).replace(/^[^가-힣a-zA-Z0-9]+/, "").trim() || label;
        return `<button class="btn btn-outline" style="flex:1 1 30%;display:inline-flex;align-items:center;justify-content:center;" onclick="reportConsumable('${esc(clean)}')">${BOX_SVG}<span>${esc(clean)}</span></button>`;
      }).join("");
    };

    window.addSupEditRow = function(val){
      const box = document.getElementById("supEditRows");
      if (!box) return;
      const row = document.createElement("div");
      row.className = "sup-edit-row";
      row.innerHTML = `<input type="text" class="sup-edit-inp" value="${esc(val || "")}" placeholder="예: 얼음컵, 물티슈" /><button type="button" class="sup-del-btn" onclick="this.parentNode.remove()">삭제</button>`;
      box.appendChild(row);
    };

    window.openQuickSuppliesEditor = function(){
      if (!isAdmin()) return;
      const cur = getQuickSupplies().map(x => String(x).replace(/^[^가-힣a-zA-Z0-9]+/, "").trim() || x);
      openEditorModal("소모품 원터치 항목 추가·수정·삭제", `
        <div id="supEditRows">${cur.map(v => `<div class="sup-edit-row"><input type="text" class="sup-edit-inp" value="${esc(v)}" /><button type="button" class="sup-del-btn" onclick="this.parentNode.remove()">삭제</button></div>`).join("")}</div>
        <button type="button" class="btn btn-outline" style="width:100%;margin-top:8px;" onclick="addSupEditRow('')">+ 새 소모품 항목 추가</button>
      `, function(){
        const lines = [...document.querySelectorAll(".sup-edit-inp")].map(i => i.value.trim()).filter(Boolean);
        if (!lines.length) return notify("최소 1개 이상 남겨 주세요.");
        DB.settings = DB.settings || {};
        DB.settings.quickSupplies = lines;
        saveDB();
        if (typeof syncAppSettingsToGoogle === "function") syncAppSettingsToGoogle();
        renderQuickSupplies();
        closeEditorModal();
        notify("소모품 원터치 항목이 저장되었습니다.");
      });
    };

    /* 3. 모든 하위 메뉴 제목·주요 버튼 이모지 → 통일 SVG */
    const EXTRA_TITLES = {
      "screen-sync": '<svg class="sev-svg-ico" stroke="#008060" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 0 1 0 4h-.09c-.66 0-1.25.4-1.51 1z"/></svg>',
      "screen-admin": '<svg class="sev-svg-ico" stroke="#334155" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
      "screen-attendance": '<svg class="sev-svg-ico" stroke="#008060" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
      "screen-alarms": '<svg class="sev-svg-ico" stroke="#F48120" viewBox="0 0 24 24"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>',
      "screen-apps": '<svg class="sev-svg-ico" stroke="#F48120" viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/></svg>'
    };
    Object.keys(EXTRA_TITLES).forEach(sid => {
      const h2 = document.querySelector("#" + sid + " .page-title");
      if (h2) {
        const clean = h2.textContent.replace(/^[^가-힣a-zA-Z0-9]+/, "").trim();
        h2.innerHTML = EXTRA_TITLES[sid] + "<span>" + clean + "</span>";
      }
    });
    document.querySelectorAll(".screen h3").forEach(h3 => {
      if (h3.querySelector("svg")) return;
      const t = h3.textContent.trim();
      const cleaned = t.replace(/^[^가-힣a-zA-Z0-9]+/, "").trim();
      if (cleaned && cleaned !== t) h3.textContent = cleaned;
    });
    document.querySelectorAll(`button[onclick*="go('cash')"], button[onclick*="go('alarms')"], button[onclick*="resetCashInputs"]`).forEach(b => {
      if (b.querySelector("svg")) return;
      const clean = b.textContent.replace(/^[^가-힣a-zA-Z0-9]+/, "").trim();
      if (clean) b.textContent = clean;
    });

    if (typeof window.go === "function") {
      const _go = window.go;
      window.go = function(sc){
        const r = _go.apply(this, arguments);
        guardGasUrlVisibility();
        if (sc === "expiry") { const db = document.getElementById("dock-expiry"); if (db) db.classList.add("active"); }
        return r;
      };
    }
    if (typeof window.refreshAdminVisibility === "function") {
      const _ra = window.refreshAdminVisibility;
      window.refreshAdminVisibility = function(){ const r = _ra.apply(this, arguments); guardGasUrlVisibility(); return r; };
    }
    setTimeout(() => { guardGasUrlVisibility(); renderQuickSupplies(); }, 180);
  } catch(e) {}
})();
</script>'''

if 'id="sevModernV270"' not in s: s=s.replace("</head>",css270+"\n</head>",1)
if 'id="sevModernV270Js"' not in s: s=s.replace("</body>",js270+"\n</body>",1)
open(p,"w",encoding="utf-8").write(s)
print("270 ok")

import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 29',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.6.0"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
css260='''<style id="sevModernV260">
#sevFontBtn { display:none!important; }
body.sev-large-text { zoom:1!important; }
.sev-fab { display:none; position:fixed; right:16px; bottom:78px; z-index:95; border:none; border-radius:999px; padding:13px 18px; background:linear-gradient(135deg,#008060 0%,#00664B 100%); color:#fff; font-size:14.5px; font-weight:900; box-shadow:0 8px 22px rgba(0,128,96,0.34); cursor:pointer; align-items:center; gap:7px; }
.sev-fab svg { width:18px; height:18px; stroke:#fff; stroke-width:2.5; fill:none; stroke-linecap:round; stroke-linejoin:round; flex-shrink:0; }
#screen-handover.active #hoFabBtn,
#screen-expiry.active #expFabBtn,
#screen-checklist.active #chkFabBtn.show-fab,
#screen-shelves.active #shelfFabBtn.show-fab,
#screen-rules.active #ruleFabBtn.show-fab { display:inline-flex!important; }
.page-title { display:inline-flex!important; align-items:center!important; gap:7px!important; }
.btn-att-big { display:inline-flex!important; align-items:center!important; justify-content:center!important; gap:8px!important; }
.btn-att-big svg { width:20px; height:20px; stroke:currentColor; stroke-width:2.4; fill:none; stroke-linecap:round; stroke-linejoin:round; }
.sev-inline-ico { width:16px; height:16px; stroke:currentColor; stroke-width:2.2; fill:none; stroke-linecap:round; stroke-linejoin:round; vertical-align:-3px; margin-right:4px; }
</style>'''
js260='''<script id="sevModernV260Js">
(function(){
  try {
    document.body.classList.remove("sev-large-text");
    const fb = document.getElementById("sevFontBtn"); if (fb) fb.remove();

    const PLUS_SVG = '<svg viewBox="0 0 24 24"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>';
    const EDIT_SVG = '<svg class="sev-inline-ico" viewBox="0 0 24 24"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>';
    const GEAR_SVG = '<svg class="sev-inline-ico" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 0 1 0 4h-.09c-.66 0-1.25.4-1.51 1z"/></svg>';

    /* 1. 출근/퇴근·홈편집·편집모드·페이지 타이틀 이모지 → 통일 SVG */
    const bIn = document.getElementById("btnQuickClockIn");
    if (bIn) bIn.innerHTML = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg><span>출근하기</span>';
    const bOut = document.getElementById("btnQuickClockOut");
    if (bOut) bOut.innerHTML = '<svg viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg><span>퇴근하기</span>';
    const heBtn = document.querySelector("button[onclick*='openHomeEditModal']");
    if (heBtn) heBtn.innerHTML = EDIT_SVG + "홈 편집";

    const EXTRA_ICONS = {
      attendance: '<svg class="sev-svg-ico" stroke="#008060" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
      checklist: '<svg class="sev-svg-ico" stroke="#008060" viewBox="0 0 24 24"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',
      handover: '<svg class="sev-svg-ico" stroke="#F48120" viewBox="0 0 24 24"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>',
      alarms: '<svg class="sev-svg-ico" stroke="#F48120" viewBox="0 0 24 24"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>'
    };
    document.querySelectorAll("#homeLauncherGrid .tile").forEach(t => {
      const id = t.getAttribute("data-tile-id"), ico = t.querySelector(".tile-icon, .ico");
      if (ico && EXTRA_ICONS[id]) ico.innerHTML = EXTRA_ICONS[id];
    });
    const TITLE_SVGS = {
      "screen-checklist": EXTRA_ICONS.checklist,
      "screen-handover": EXTRA_ICONS.handover,
      "screen-cash": '<svg class="sev-svg-ico" stroke="#008060" viewBox="0 0 24 24"><rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/></svg>',
      "screen-expiry": '<svg class="sev-svg-ico" stroke="#F48120" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
      "screen-shelves": '<svg class="sev-svg-ico" stroke="#008060" viewBox="0 0 24 24"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/></svg>',
      "screen-rules": '<svg class="sev-svg-ico" stroke="#334155" viewBox="0 0 24 24"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>',
      "screen-records": '<svg class="sev-svg-ico" stroke="#EE2526" viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>'
    };
    Object.keys(TITLE_SVGS).forEach(sid => {
      const h2 = document.querySelector("#" + sid + " .page-title");
      if (h2) {
        const clean = h2.textContent.replace(/^[^가-힣a-zA-Z0-9]+/, "").trim();
        h2.innerHTML = TITLE_SVGS[sid] + "<span>" + clean + "</span>";
      }
    });

    /* 2. 전 화면 플로팅 액션 버튼(FAB) 통일 (.sev-fab) */
    const hoFab = document.getElementById("hoFabBtn");
    if (hoFab) { hoFab.classList.add("sev-fab"); hoFab.innerHTML = PLUS_SVG + "<span>전달 작성</span>"; }
    const expFab = document.getElementById("expFabBtn");
    if (expFab) { expFab.classList.add("sev-fab"); expFab.innerHTML = PLUS_SVG + "<span>폐기 등록</span>"; }

    function addAdminFab(screenId, fabId, label, fnName){
      const sc = document.getElementById(screenId);
      if (!sc || document.getElementById(fabId)) return;
      const b = document.createElement("button");
      b.id = fabId; b.type = "button"; b.className = "sev-fab";
      b.innerHTML = PLUS_SVG + "<span>" + label + "</span>";
      b.onclick = () => { if (typeof window[fnName] === "function") window[fnName](); };
      sc.appendChild(b);
    }
    addAdminFab("screen-checklist", "chkFabBtn", "새 업무", "openTaskEditor");
    addAdminFab("screen-shelves", "shelfFabBtn", "진열대 추가", "openShelfEditor");
    addAdminFab("screen-rules", "ruleFabBtn", "새 규칙", "openRuleEditor");

    function syncAllFabsAndEditBtn(){
      const ad = typeof isAdmin === "function" && isAdmin();
      ["chkFabBtn","shelfFabBtn","ruleFabBtn"].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.classList.toggle("show-fab", ad);
      });
      const eb = document.getElementById("adminEditToggleBtn");
      if (eb) eb.innerHTML = GEAR_SVG + (window._adminEditMode ? "편집 중" : "편집");
    }
    if (typeof window.syncAdminEditModeUI === "function") {
      const _sa = window.syncAdminEditModeUI;
      window.syncAdminEditModeUI = function(){ _sa.apply(this, arguments); syncAllFabsAndEditBtn(); };
    }
    if (typeof window.toggleHoComposer === "function") {
      const _th = window.toggleHoComposer;
      window.toggleHoComposer = function(){ _th.apply(this, arguments); const b=document.getElementById("hoFabBtn"), c=document.getElementById("hoComposeCard"); if(b&&c) b.innerHTML = c.classList.contains("ho-collapsed") ? (PLUS_SVG+"<span>전달 작성</span>") : "<span>✕ 닫기</span>"; };
    }
    if (typeof window.toggleExpComposer === "function") {
      const _te = window.toggleExpComposer;
      window.toggleExpComposer = function(){ _te.apply(this, arguments); const b=document.getElementById("expFabBtn"), c=document.getElementById("expComposeCard"); if(b&&c) b.innerHTML = c.classList.contains("exp-collapsed") ? (PLUS_SVG+"<span>폐기 등록</span>") : "<span>✕ 닫기</span>"; };
    }
    setTimeout(syncAllFabsAndEditBtn, 180);
  } catch(e) {}
})();
</script>'''
if 'id="sevModernV260"' not in s: s=s.replace("</head>",css260+"\n</head>",1)
if 'id="sevModernV260Js"' not in s: s=s.replace("</body>",js260+"\n</body>",1)
open(p,"w",encoding="utf-8").write(s)
print("260 ok")

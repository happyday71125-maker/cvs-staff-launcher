import os,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else "."
D=os.path.dirname(os.path.abspath(__file__))
subprocess.check_call([sys.executable,os.path.join(D,"patch_v250a.py"),R])
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
js250='''<script id="sevModernV250Js">
function toggleExpComposer(forceOpen){
  const card = document.getElementById("expComposeCard"), fab = document.getElementById("expFabBtn");
  if (!card) return;
  const open = (forceOpen === true) ? true : (forceOpen === false ? false : card.classList.contains("exp-collapsed"));
  card.classList.toggle("exp-collapsed", !open);
  if (fab) fab.textContent = open ? "✕ 등록 닫기" : "+ 폐기 등록";
  if (open) card.scrollIntoView({ behavior: "smooth", block: "start" });
}
(function(){
  try {
    /* 1. 폐기 화면 작성창 접기 + 플로팅 버튼 */
    const expInp = document.getElementById("expProductName") || document.querySelector("#screen-expiry input");
    if (expInp) {
      const card = expInp.closest(".card");
      if (card) { card.id = "expComposeCard"; card.classList.add("exp-collapsed"); }
    }
    const se = document.getElementById("screen-expiry");
    if (se && !document.getElementById("expFabBtn")) {
      const fab = document.createElement("button");
      fab.id = "expFabBtn"; fab.type = "button"; fab.textContent = "+ 폐기 등록";
      fab.onclick = () => toggleExpComposer();
      se.appendChild(fab);
    }
    if (typeof window.addExpiryLog === "function") {
      const _ae = window.addExpiryLog;
      window.addExpiryLog = function(){ const r = _ae.apply(this, arguments); toggleExpComposer(false); return r; };
    }

    /* 2. 통일된 벡터 SVG 아이콘 교체 (홈 타일 + 하단 독 + 히어로 카드) */
    const ICONS = {
      shelves: '<svg class="sev-svg-ico" stroke="#008060" viewBox="0 0 24 24"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>',
      expiry: '<svg class="sev-svg-ico" stroke="#F48120" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
      cash: '<svg class="sev-svg-ico" stroke="#008060" viewBox="0 0 24 24"><rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/></svg>',
      rules: '<svg class="sev-svg-ico" stroke="#334155" viewBox="0 0 24 24"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>',
      records: '<svg class="sev-svg-ico" stroke="#EE2526" viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
      sync: '<svg class="sev-svg-ico" stroke="#008060" viewBox="0 0 24 24"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>',
      admin: '<svg class="sev-svg-ico" stroke="#334155" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 0 1 0 4h-.09c-.66 0-1.25.4-1.51 1z"/></svg>',
      apps: '<svg class="sev-svg-ico" stroke="#F48120" viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/></svg>'
    };
    document.querySelectorAll("#homeLauncherGrid .tile").forEach(t => {
      const id = t.getAttribute("data-tile-id");
      const ico = t.querySelector(".tile-icon, .ico");
      if (ico && ICONS[id]) ico.innerHTML = ICONS[id];
    });
    const DOCK = {
      "dock-home": '<svg viewBox="0 0 24 24"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>',
      "dock-attendance": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
      "dock-checklist": '<svg viewBox="0 0 24 24"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',
      "dock-cash": '<svg viewBox="0 0 24 24"><rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/></svg>',
      "dock-sync": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 0 1 0 4h-.09c-.66 0-1.25.4-1.51 1z"/></svg>'
    };
    Object.keys(DOCK).forEach(k => {
      const btn = document.getElementById(k);
      const ic = btn && btn.querySelector(".dock-ico");
      if (ic) ic.innerHTML = DOCK[k];
    });
    const ht = document.querySelector("#homeHeroCards .task-card .hero-title");
    if (ht) ht.innerHTML = '<svg class="sev-svg-ico" style="width:18px;height:18px;" stroke="#008060" viewBox="0 0 24 24"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg><span>오늘 업무</span>';
    const hh = document.querySelector("#homeHeroCards .ho-card .hero-title");
    if (hh) hh.innerHTML = '<svg class="sev-svg-ico" style="width:18px;height:18px;" stroke="#F48120" viewBox="0 0 24 24"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg><span>인수인계</span>';
  } catch(e) {}
})();
</script>'''
if 'id="sevModernV250Js"' not in s: s=s.replace("</body>",js250+"\n</body>",1)
open(p,"w",encoding="utf-8").write(s)
print("250 main ok")

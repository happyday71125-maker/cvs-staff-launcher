import os,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else "."
D=os.path.dirname(os.path.abspath(__file__))
subprocess.check_call([sys.executable,os.path.join(D,"patch_v240a.py"),R])
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
js240='''<script id="sevModernV240Js">
window._adminEditMode = false;
function syncAdminEditModeUI(){
  const ad = typeof isAdmin === "function" && isAdmin();
  const btn = document.getElementById("adminEditToggleBtn");
  if (btn) {
    btn.style.display = ad ? "inline-block" : "none";
    btn.classList.toggle("on", !!window._adminEditMode);
    btn.textContent = window._adminEditMode ? "⚙️ 편집 중" : "⚙️ 편집";
  }
  document.body.classList.toggle("admin-view-clean", ad && !window._adminEditMode);
}
function toggleAdminEditMode(){
  if (typeof isAdmin !== "function" || !isAdmin()) return;
  window._adminEditMode = !window._adminEditMode;
  syncAdminEditModeUI();
  if (typeof notify === "function") notify(window._adminEditMode ? "⚙️ 관리자 편집 모드가 켜졌습니다." : "✅ 깔끔한 보기 모드로 전환되었습니다.");
}
function toggleHoComposer(forceOpen){
  const card = document.getElementById("hoComposeCard"), fab = document.getElementById("hoFabBtn");
  if (!card) return;
  const open = (forceOpen === true) ? true : (forceOpen === false ? false : card.classList.contains("ho-collapsed"));
  card.classList.toggle("ho-collapsed", !open);
  if (fab) fab.textContent = open ? "✕ 작성 닫기" : "✏️ 전달 작성";
  if (open) { card.scrollIntoView({ behavior: "smooth", block: "start" }); const tx = document.getElementById("handoverText"); if (tx) setTimeout(() => tx.focus(), 180); }
}
function stepCashDenom(unit, delta){
  const el = document.getElementById("denom_" + unit);
  if (!el) return;
  const cur = Math.max(0, parseInt(el.value || "0", 10) || 0);
  el.value = String(Math.max(0, cur + delta));
  if (typeof recalcCash === "function") recalcCash();
}
function enhanceCashScreen(){
  const box = document.getElementById("cashDenomRows");
  if (box) {
    box.querySelectorAll("input[id^='denom_']").forEach(inp => {
      if (inp.parentNode && inp.parentNode.classList.contains("cash-step-wrap")) return;
      const unit = inp.id.replace("denom_", "");
      const wrap = document.createElement("div");
      wrap.className = "cash-step-wrap";
      const bm = document.createElement("button"); bm.type = "button"; bm.className = "cash-step-btn"; bm.textContent = "−"; bm.onclick = () => stepCashDenom(unit, -1);
      const bp = document.createElement("button"); bp.type = "button"; bp.className = "cash-step-btn"; bp.textContent = "+"; bp.onclick = () => stepCashDenom(unit, 1);
      inp.parentNode.insertBefore(wrap, inp);
      wrap.appendChild(bm); wrap.appendChild(inp); wrap.appendChild(bp);
    });
  }
  const sc = document.getElementById("screen-cash");
  if (sc && !document.getElementById("cashStickyBar")) {
    const bar = document.createElement("div");
    bar.id = "cashStickyBar";
    bar.innerHTML = '<div><div style="font-size:11.5px;color:#4E5968;font-weight:700;">실제 합계 · 과부족</div><div style="display:flex;align-items:baseline;gap:8px;"><strong id="cashStickySum" style="font-size:18px;color:#191F28;">0원</strong><span id="cashStickyDiff" style="font-size:13px;font-weight:800;color:#008060;">±0원</span></div></div><button type="button" class="btn" style="padding:10px 18px;font-size:14.5px;white-space:nowrap;" onclick="saveCashLog()">시재 저장</button>';
    sc.appendChild(bar);
  }
  const s1 = document.getElementById("countedCashDisplay"), d1 = document.getElementById("diffCashDisplay");
  const s2 = document.getElementById("cashStickySum"), d2 = document.getElementById("cashStickyDiff");
  if (s1 && s2) s2.textContent = s1.textContent;
  if (d1 && d2) { d2.textContent = d1.textContent; d2.style.color = d1.style.color || "#008060"; }
}
function collapseDoneChecklistItems(){
  const cont = document.getElementById("taskList") || document.getElementById("checklistList") || document.getElementById("checklistItems");
  if (!cont) return;
  const old = cont.querySelector(".done-tasks-acc"); if (old) old.remove();
  const cards = [...cont.children].filter(el => el.classList && (el.classList.contains("done") || el.textContent.includes("✅ 완료")));
  if (!cards.length) return;
  const det = document.createElement("details");
  det.className = "done-tasks-acc";
  det.innerHTML = `<summary><span>✅ 완료한 업무 (${cards.length}건)</span><span>펼쳐보기 ▾</span></summary><div class="done-acc-body"></div>`;
  const body = det.querySelector(".done-acc-body");
  cards.forEach(c => body.appendChild(c));
  cont.appendChild(det);
}
(function(){
  try {
    const fb = document.getElementById("sevFontBtn");
    if (fb && !document.getElementById("adminEditToggleBtn")) {
      const eb = document.createElement("button");
      eb.id = "adminEditToggleBtn"; eb.type = "button"; eb.textContent = "⚙️ 편집";
      eb.onclick = toggleAdminEditMode;
      fb.parentNode.insertBefore(eb, fb);
    }
    const hoTx = document.getElementById("handoverText");
    if (hoTx) {
      const card = hoTx.closest(".card");
      if (card) { card.id = "hoComposeCard"; card.classList.add("ho-collapsed"); }
    }
    const sh = document.getElementById("screen-handover");
    if (sh && !document.getElementById("hoFabBtn")) {
      const fab = document.createElement("button");
      fab.id = "hoFabBtn"; fab.type = "button"; fab.textContent = "✏️ 전달 작성";
      fab.onclick = () => toggleHoComposer();
      sh.appendChild(fab);
    }
    if (typeof window.recalcCash === "function") {
      const _rc = window.recalcCash;
      window.recalcCash = function(){ const r = _rc.apply(this, arguments); enhanceCashScreen(); return r; };
    }
    if (typeof window.renderChecklist === "function") {
      const _cl = window.renderChecklist;
      window.renderChecklist = function(){ const r = _cl.apply(this, arguments); collapseDoneChecklistItems(); syncAdminEditModeUI(); return r; };
    }
    if (typeof window.renderHandover === "function") {
      const _ho = window.renderHandover;
      window.renderHandover = function(){ const r = _ho.apply(this, arguments); syncAdminEditModeUI(); return r; };
    }
    if (typeof window.addHandover === "function") {
      const _ah = window.addHandover;
      window.addHandover = function(){ const r = _ah.apply(this, arguments); toggleHoComposer(false); return r; };
    }
    if (typeof window.go === "function") {
      const _go = window.go;
      window.go = function(sc){ const r = _go.apply(this, arguments); syncAdminEditModeUI(); if (sc === "cash") setTimeout(enhanceCashScreen, 30); return r; };
    }
    if (typeof window.renderHome === "function") {
      const _rh = window.renderHome;
      window.renderHome = function(){ const r = _rh.apply(this, arguments); syncAdminEditModeUI(); return r; };
    }
    setTimeout(() => { syncAdminEditModeUI(); enhanceCashScreen(); }, 150);
  } catch(e) {}
})();
</script>'''
if 'id="sevModernV240Js"' not in s: s=s.replace("</body>",js240+"\n</body>",1)
open(p,"w",encoding="utf-8").write(s)
print("240 main ok")

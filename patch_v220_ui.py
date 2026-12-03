import os,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
sev_css='''<style id="sevModernTheme">
:root {
  --primary: #008060 !important;
  --primary-dark: #00664B !important;
  --danger: #EE2526 !important;
  --warn: #F48120 !important;
  --bg: #F2F4F6 !important;
  --card: #FFFFFF !important;
  --border: #E5E8EB !important;
  --text: #191F28 !important;
  --muted: #4E5968 !important;
}
body { background: #F2F4F6 !important; font-family: "Pretendard","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif !important; }
body.sev-large-text { zoom: 1.12; }
#sevStripe { height: 5px; width: 100%; display: grid; grid-template-columns: 1fr 1fr 1fr; position: sticky; top: 0; z-index: 9999; }
#sevStripe span:nth-child(1) { background: #F48120; }
#sevStripe span:nth-child(2) { background: #008060; }
#sevStripe span:nth-child(3) { background: #EE2526; }
.topbar { background: linear-gradient(135deg, #007054 0%, #005841 100%) !important; box-shadow: 0 4px 16px rgba(0,88,65,0.18) !important; border-bottom: none !important; }
.card { border-radius: 20px !important; border: 1px solid #E5E8EB !important; box-shadow: 0 4px 18px rgba(15,23,42,0.055) !important; }
.staff-quick-att-bar { border-radius: 20px !important; border-top: 4px solid #008060 !important; box-shadow: 0 6px 20px rgba(15,23,42,0.065) !important; }
.btn { border-radius: 14px !important; font-weight: 800 !important; }
.btn-primary, .btn:not(.btn-outline):not(.btn-gray):not(.btn-danger) { background: #008060; }
.hero-card { border-radius: 20px !important; background: #FFFFFF !important; border: 1px solid #E5E8EB !important; box-shadow: 0 4px 18px rgba(15,23,42,0.055) !important; }
.hero-card.tasks { border-bottom: 4px solid #008060 !important; background: #FFFFFF !important; }
.hero-card.handover { border-bottom: 4px solid #F48120 !important; background: #FFFFFF !important; }
.hero-badge { background: #EE2526 !important; border-radius: 999px !important; }
.hero-badge.ok { background: #008060 !important; }
.tile, .app-tile { border-radius: 18px !important; border: 1px solid #E5E8EB !important; box-shadow: 0 3px 12px rgba(15,23,42,0.045) !important; transition: transform .12s ease !important; }
.tile:active, .app-tile:active { transform: scale(0.97) !important; }
.launcher-dock { background: rgba(255,255,255,0.95) !important; backdrop-filter: blur(14px) !important; border-top: 1px solid #E5E8EB !important; }
.dock-btn.active { color: #008060 !important; font-weight: 800 !important; }
.wd-chip.active, .tab.active { background: #008060 !important; border-color: #008060 !important; color: #FFFFFF !important; }
#sevFontBtn { border: 1.5px solid rgba(255,255,255,0.5); background: rgba(255,255,255,0.16); color: #fff; font-size: 12px; font-weight: 800; padding: 4px 9px; border-radius: 999px; cursor: pointer; margin-right: 4px; }
#sevFontBtn.on { background: #F48120; border-color: #F48120; }
</style>'''
sev_js='''<script>
function toggleSevLargeText(){
  const on = document.body.classList.toggle("sev-large-text");
  try { localStorage.setItem("SEV_LARGE_TEXT", on ? "1" : "0"); } catch(e) {}
  const b = document.getElementById("sevFontBtn");
  if (b) { b.classList.toggle("on", on); b.textContent = on ? "가- 보통" : "가+ 큰글씨"; }
}
(function(){
  try {
    if (!document.getElementById("sevStripe")) {
      const d = document.createElement("div");
      d.id = "sevStripe";
      d.innerHTML = "<span></span><span></span><span></span>";
      document.body.insertBefore(d, document.body.firstChild);
    }
    const sw = document.querySelector(".topbar button[onclick*='openLoginModal']");
    if (sw && !document.getElementById("sevFontBtn")) {
      const b = document.createElement("button");
      b.id = "sevFontBtn"; b.type = "button"; b.textContent = "가+ 큰글씨";
      b.onclick = toggleSevLargeText;
      sw.parentNode.insertBefore(b, sw);
    }
    if (localStorage.getItem("SEV_LARGE_TEXT") === "1") toggleSevLargeText();
  } catch(e) {}
})();
</script>'''
if 'id="sevModernTheme"' not in s:
    s = s.replace("</head>", sev_css + "\n</head>", 1)
if 'function toggleSevLargeText' not in s:
    s = s.replace("</body>", sev_js + "\n</body>", 1)
open(p,"w",encoding="utf-8").write(s)
print("220 ui ok")

import os,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else "."
D=os.path.dirname(os.path.abspath(__file__))
subprocess.check_call([sys.executable,os.path.join(D,"patch_v230a.py"),R])
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
c2='''<style id="sevModernV230b">
#homeHeroCards.hero-2col { gap:12px!important; margin:10px 0 14px 0!important; }
#homeHeroCards .hero-card { background:#FFFFFF!important; border:none!important; border-radius:22px!important; padding:15px 14px!important; box-shadow:0 4px 18px rgba(15,23,42,0.055)!important; min-height:132px!important; }
#homeHeroCards .hero-card.task-card { border-bottom:4px solid #008060!important; }
#homeHeroCards .hero-card.ho-card { border-bottom:4px solid #F48120!important; }
#homeHeroCards .hero-title { font-size:15.5px!important; font-weight:900!important; color:#191F28!important; }
#homeHeroCards .hero-badge { background:#FDECEC!important; color:#EE2526!important; border-radius:999px!important; padding:3px 9px!important; font-size:11.5px!important; font-weight:900!important; }
#homeHeroCards .hero-badge.ok { background:#E6F4F0!important; color:#008060!important; }
#homeHeroCards .hero-item { background:#F8FAFC!important; border-radius:10px!important; padding:6px 8px!important; font-size:12.5px!important; font-weight:700!important; color:#374151!important; }
#homeHeroCards .hero-foot { color:#008060!important; font-weight:800!important; font-size:12px!important; }
#homeHeroCards .ho-card .hero-foot { color:#C25E0A!important; }
#homeLauncherGrid.launcher-grid { grid-template-columns:repeat(2,1fr)!important; gap:10px!important; }
#homeLauncherGrid .tile { flex-direction:row!important; align-items:center!important; justify-content:flex-start!important; text-align:left!important; gap:11px!important; padding:14px 13px!important; border-radius:18px!important; border:none!important; background:#FFFFFF!important; box-shadow:0 3px 14px rgba(15,23,42,0.05)!important; min-height:72px!important; }
#homeLauncherGrid .tile .tile-icon, #homeLauncherGrid .tile .ico { width:40px!important; height:40px!important; border-radius:13px!important; background:#E6F4F0!important; display:flex!important; align-items:center!important; justify-content:center!important; font-size:22px!important; margin:0!important; flex-shrink:0!important; }
#homeLauncherGrid .tile[data-tile-id="expiry"] .tile-icon, #homeLauncherGrid .tile[data-tile-id="expiry"] .ico { background:#FFF2E6!important; }
#homeLauncherGrid .tile[data-tile-id="cash"] .tile-icon, #homeLauncherGrid .tile[data-tile-id="cash"] .ico { background:#E6F4F0!important; }
#homeLauncherGrid .tile[data-tile-id="rules"] .tile-icon, #homeLauncherGrid .tile[data-tile-id="rules"] .ico { background:#EEF2F6!important; }
#homeLauncherGrid .tile[data-tile-id="records"] .tile-icon, #homeLauncherGrid .tile[data-tile-id="records"] .ico { background:#FDECEC!important; }
#homeLauncherGrid .tile .tile-title, #homeLauncherGrid .tile .title { font-size:14.5px!important; font-weight:800!important; color:#191F28!important; margin:0!important; line-height:1.25!important; }
#homeLauncherGrid .tile .tile-sub, #homeLauncherGrid .tile .sub { font-size:11.5px!important; color:#8B95A1!important; font-weight:600!important; margin-top:2px!important; line-height:1.25!important; }
#staffNextTaskCard { display:none!important; }
.modal-box { border-radius:24px!important; border:none!important; box-shadow:0 16px 48px rgba(15,23,42,0.22)!important; }
</style>'''
v230_js='''<script>
(function(){
  try {
    const cw = document.querySelector(".hud-clock-wrap");
    if (cw && !cw.querySelector(".sev-brand-badge")) {
      const b = document.createElement("span");
      b.className = "sev-brand-badge"; b.textContent = "7";
      cw.insertBefore(b, cw.firstChild);
    }
    document.querySelectorAll("#homeLauncherGrid .tile").forEach(t => {
      if (t.querySelector(".tile-text-wrap")) return;
      const ico = t.querySelector(".tile-icon, .ico, .t-ico");
      const wrap = document.createElement("div");
      wrap.className = "tile-text-wrap";
      wrap.style.cssText = "min-width:0;flex:1;";
      [...t.childNodes].forEach(n => { if (n !== ico && !(n.classList && n.classList.contains("tile-badge"))) wrap.appendChild(n); });
      t.appendChild(wrap);
    });
  } catch(e) {}
})();
</script>'''

if 'id="sevModernV230b"' not in s: s=s.replace("</head>",c2+"\n</head>",1)
if 'className = "sev-brand-badge"' not in s: s=s.replace("</body>",v230_js+"\n</body>",1)
open(p,"w",encoding="utf-8").write(s)
print("230 main ok")

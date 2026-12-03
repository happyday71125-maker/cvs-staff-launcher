import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 26',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.3.0"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
c1='''<style id="sevModernV230">
:root { --primary:#008060!important; --primary-dark:#00664B!important; --danger:#EE2526!important; --warn:#F48120!important; --bg:#F2F4F6!important; --card:#FFFFFF!important; --border:#E5E8EB!important; --text:#191F28!important; --muted:#4E5968!important; }
body { background:#F2F4F6!important; color:#191F28!important; font-family:"Pretendard","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif!important; }
header.topbar { background:rgba(255,255,255,0.96)!important; color:#191F28!important; border-bottom:1px solid #E5E8EB!important; box-shadow:0 2px 12px rgba(15,23,42,0.04)!important; padding:10px 14px 10px 14px!important; }
header.topbar .hud-clock { color:#191F28!important; font-weight:900!important; letter-spacing:-0.6px!important; }
header.topbar .hud-date, header.topbar .hud-sys { color:#4E5968!important; font-weight:700!important; }
header.topbar .user-pill { color:#191F28!important; font-weight:800!important; }
header.topbar #topUserName { color:#191F28!important; font-size:15.5px!important; font-weight:900!important; }
header.topbar .badge { background:#E6F4F0!important; color:#00664B!important; border:none!important; font-weight:800!important; }
header.topbar .btn-sm { background:#F2F4F6!important; color:#191F28!important; border:1px solid #E5E8EB!important; border-radius:999px!important; font-weight:800!important; padding:6px 11px!important; }
header.topbar #topLogoutBtn { background:#FDECEC!important; color:#EE2526!important; border-color:#FECACA!important; }
header.topbar #sevFontBtn { background:#F2F4F6!important; color:#191F28!important; border:1px solid #E5E8EB!important; border-radius:999px!important; padding:6px 10px!important; }
header.topbar #sevFontBtn.on { background:#008060!important; color:#FFFFFF!important; border-color:#008060!important; }
header.topbar .alarm-banner { background:#E6F4F0!important; color:#00664B!important; border-radius:12px!important; border:none!important; margin-top:8px!important; padding:8px 12px!important; font-weight:800!important; }
.sev-brand-badge { display:inline-flex; align-items:center; justify-content:center; width:30px; height:30px; border-radius:10px; background:#008060; color:#fff; font-weight:900; font-size:15px; position:relative; overflow:hidden; margin-right:6px; flex-shrink:0; vertical-align:middle; }
.sev-brand-badge::before { content:""; position:absolute; top:0; left:0; right:0; height:3.5px; background:#F48120; }
.sev-brand-badge::after { content:""; position:absolute; bottom:0; left:0; right:0; height:3.5px; background:#EE2526; }
#staffQuickAttBar.staff-att-sticky { margin:12px 14px 4px 14px!important; background:#FFFFFF!important; border-radius:22px!important; border:none!important; border-top:4px solid #008060!important; padding:14px 16px!important; box-shadow:0 4px 20px rgba(15,23,42,0.06)!important; position:relative!important; top:auto!important; }
#staffQuickAttBar .staff-att-meta { margin-bottom:10px!important; font-size:13.5px!important; font-weight:800!important; color:#191F28!important; }
#staffQuickAttBar .btn-xs { background:#FFF2E6!important; color:#C25E0A!important; border:none!important; border-radius:999px!important; padding:5px 10px!important; font-weight:800!important; }
#staffQuickAttBar .btn-att-big { border-radius:15px!important; padding:14px 12px!important; font-size:16px!important; font-weight:900!important; border:none!important; }
#staffQuickAttBar .btn-att-in { background:linear-gradient(135deg,#008060 0%,#00664B 100%)!important; color:#fff!important; box-shadow:0 6px 14px rgba(0,128,96,0.22)!important; }
#staffQuickAttBar .btn-att-out { background:linear-gradient(135deg,#EE2526 0%,#C81D1E 100%)!important; color:#fff!important; }
#staffQuickAttBar .btn-att-dim { background:#F2F4F6!important; color:#8B95A1!important; box-shadow:none!important; }

</style>'''
if 'id="sevModernV230"' not in s: s=s.replace("</head>",c1+"\n</head>",1)
open(p,"w",encoding="utf-8").write(s)
print("230a ok")

import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 28',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.5.0"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
css250='''<style id="sevModernV250">
/* 1. 상단 헤더 1줄 초슬림 압축 */
header.topbar { padding:8px 14px!important; display:flex!important; align-items:center!important; justify-content:space-between!important; gap:8px!important; flex-wrap:nowrap!important; }
header.topbar .hud-top { display:flex!important; align-items:center!important; margin:0!important; padding:0!important; flex:0 0 auto!important; }
header.topbar .hud-sys, header.topbar #dateNow, header.topbar .alarm-banner, header.topbar #topWorkState, header.topbar #topSyncBadge { display:none!important; }
header.topbar .hud-clock { font-size:15px!important; font-weight:900!important; color:#4E5968!important; margin-left:2px!important; }
header.topbar .topbar-row { flex:1!important; min-width:0!important; margin:0!important; padding:0!important; display:flex!important; align-items:center!important; justify-content:space-between!important; gap:6px!important; }
header.topbar .user-pill { gap:4px!important; min-width:0!important; overflow:hidden!important; }
header.topbar #topUserName { font-size:15px!important; white-space:nowrap!important; overflow:hidden!important; text-overflow:ellipsis!important; }
header.topbar .btn-sm, header.topbar #sevFontBtn, header.topbar #adminEditToggleBtn { padding:5px 9px!important; font-size:11.5px!important; white-space:nowrap!important; }

/* 2. 출근/퇴근 단일 집중 버튼 (비활성 버튼 숨김 → 활성 버튼 100% 폭) */
#staffQuickAttBar .staff-att-btns { display:flex!important; gap:0!important; }
#staffQuickAttBar .btn-att-big { flex:1 1 100%!important; width:100%!important; padding:15px 14px!important; font-size:17px!important; }
#staffQuickAttBar .btn-att-big.btn-att-dim { display:none!important; }

/* 3. 폐기 화면 작성창 접기 + 우측 하단 플로팅 버튼 */
#expComposeCard.exp-collapsed { display:none!important; }
#expFabBtn { display:none; position:fixed; right:16px; bottom:78px; z-index:95; border:none; border-radius:999px; padding:13px 18px; background:linear-gradient(135deg,#F48120 0%,#D96B0C 100%); color:#fff; font-size:14.5px; font-weight:900; box-shadow:0 8px 22px rgba(244,129,32,0.34); cursor:pointer; }
#screen-expiry.active #expFabBtn { display:inline-flex; align-items:center; gap:6px; }

/* 4. 통일 SVG 아이콘 정렬 */
.sev-svg-ico { width:21px; height:21px; stroke-width:2.2; stroke-linecap:round; stroke-linejoin:round; fill:none; display:block; }
.launcher-dock .dock-ico { display:flex!important; align-items:center!important; justify-content:center!important; height:24px!important; }
.launcher-dock .dock-ico svg { width:21px; height:21px; stroke:currentColor; stroke-width:2.1; fill:none; stroke-linecap:round; stroke-linejoin:round; }
#homeHeroCards .hero-title { display:inline-flex!important; align-items:center!important; gap:6px!important; }
</style>'''
if 'id="sevModernV250"' not in s: s=s.replace("</head>",css250+"\n</head>",1)
open(p,"w",encoding="utf-8").write(s)
print("250a ok")

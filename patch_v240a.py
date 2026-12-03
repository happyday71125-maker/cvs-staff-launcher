import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 27',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.4.0"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
css240='''<style id="sevModernV240">
#hoFabBtn { display:none; position:fixed; right:16px; bottom:78px; z-index:95; border:none; border-radius:999px; padding:13px 18px; background:linear-gradient(135deg,#008060 0%,#00664B 100%); color:#fff; font-size:14.5px; font-weight:900; box-shadow:0 8px 22px rgba(0,128,96,0.34); cursor:pointer; }
#screen-handover.active #hoFabBtn { display:inline-flex; align-items:center; gap:6px; }
#hoComposeCard.ho-collapsed { display:none!important; }
.cash-step-wrap { display:inline-flex!important; align-items:center!important; gap:6px!important; background:#F2F4F6; padding:3px; border-radius:12px; }
.cash-step-btn { width:34px; height:34px; border:none; border-radius:9px; background:#FFFFFF; color:#191F28; font-size:20px; font-weight:900; cursor:pointer; box-shadow:0 1px 3px rgba(0,0,0,0.08); flex-shrink:0; }
.cash-step-btn:active { background:#E6F4F0; color:#008060; }
.cash-step-wrap input { width:58px!important; text-align:center!important; margin:0!important; padding:6px 4px!important; border:none!important; background:transparent!important; font-weight:900!important; font-size:15px!important; }
#cashStickyBar { display:none; position:fixed; left:0; right:0; bottom:66px; z-index:94; background:rgba(255,255,255,0.97); backdrop-filter:blur(12px); border-top:1.5px solid #E5E8EB; padding:10px 14px; box-shadow:0 -4px 16px rgba(15,23,42,0.08); max-width:820px; margin:0 auto; }
#screen-cash.active #cashStickyBar { display:flex; align-items:center; justify-content:space-between; gap:10px; }
#screen-cash.active { padding-bottom:145px!important; }
.done-tasks-acc { margin-top:12px; background:#FFFFFF; border:1px solid #E5E8EB; border-radius:18px; padding:10px 14px; box-shadow:0 2px 10px rgba(15,23,42,0.04); }
.done-tasks-acc summary { font-size:14px; font-weight:800; color:#008060; cursor:pointer; list-style:none; display:flex; align-items:center; justify-content:space-between; padding:4px 2px; }
.done-tasks-acc summary::-webkit-details-marker { display:none; }
.done-tasks-acc .done-acc-body { margin-top:10px; }
#adminEditToggleBtn { display:none; background:#F2F4F6; color:#191F28; border:1px solid #E5E8EB; border-radius:999px; padding:6px 10px; font-size:12px; font-weight:800; cursor:pointer; margin-right:4px; }
#adminEditToggleBtn.on { background:#F48120!important; color:#FFFFFF!important; border-color:#F48120!important; }
body.admin-view-clean #adminRecurringOrderBox,
body.admin-view-clean #editSuppliesBtn,
body.admin-view-clean #hoRemindMinSel,
body.admin-view-clean .admin-inline-hint,
body.admin-view-clean button[onclick*="openTaskEditor"],
body.admin-view-clean button[onclick*="deleteTask"],
body.admin-view-clean button[onclick*="moveTask"],
body.admin-view-clean button[onclick*="openHandoverEditor"],
body.admin-view-clean button[onclick*="deleteHandover"] { display:none!important; }
</style>'''
if 'id="sevModernV240"' not in s: s=s.replace("</head>",css240+"\n</head>",1)
open(p,"w",encoding="utf-8").write(s)
print("240a ok")

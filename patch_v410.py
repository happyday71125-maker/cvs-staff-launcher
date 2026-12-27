import os, sys, re
root = sys.argv[1] if len(sys.argv) > 1 else "."

gp = os.path.join(root, "app", "build.gradle")
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 52", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "4.1.0"', g)
open(gp, "w", encoding="utf-8").write(g)

hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")
h = open(hp, encoding="utf-8").read()

# Fix empty-sheet sync for Expiry_Logs and Handover so cleared sheets clear stale local badges
h = h.replace("if (Array.isArray(json.Expiry_Logs) && json.Expiry_Logs.length)", "if (Array.isArray(json.Expiry_Logs))", 1)
h = h.replace("if (Array.isArray(json.Handover) && json.Handover.length)", "if (Array.isArray(json.Handover))", 1)

SNIP = "\n".join([
  '<style id="v410-styles">.btn-busy-lock{opacity:0.55!important;pointer-events:none!important;transition:opacity 0.15s;}</style>',
  '<script id="v410-script">(function(){',
  'const _locks=Object.create(null);',
  'function acquireLock(key,coolMs,maxMs){const now=Date.now(),cur=_locks[key];if(cur&&cur>now)return false;_locks[key]=now+(maxMs||8000);return true;}',
  'function releaseLock(key,coolMs){_locks[key]=Date.now()+(coolMs||1200);}',
  'function wrapLock(fnName,keyFn,coolMs,maxMs){const orig=window[fnName];if(typeof orig!=="function")return;window[fnName]=function(){const key=typeof keyFn==="function"?keyFn(arguments):String(keyFn);if(!acquireLock(key,coolMs,maxMs))return;try{const res=orig.apply(this,arguments);if(res&&typeof res.then==="function"){return res.finally(()=>releaseLock(key,coolMs));}releaseLock(key,coolMs);return res;}catch(e){releaseLock(key,400);throw e;}};}',
  'wrapLock("quickStaffClockIn","attIn",2500,8000);',
  'wrapLock("doClockIn","attIn",2500,8000);',
  'wrapLock("doClockOut","attOut",2500,8000);',
  'wrapLock("quickStaffClockOut","attOut",1500,5000);',
  'wrapLock("confirmOvertimeSwitch","attOt",2500,8000);',
  'wrapLock("completeTask",a=>"task_"+a[0],2500,8000);',
  'wrapLock("submitCashLog","cashSave",2500,8000);',
  'wrapLock("addHandover","addHo",1800,8000);',
  'wrapLock("addExpiryItem","addExp",1800,8000);',
  'wrapLock("sendChatMessage","sendChat",900,6000);',
  'wrapLock("confirmHandover",a=>"hoConf_"+a[0],1200,5000);',
  'wrapLock("confirmAllBriefing","hoConfAll",1500,5000);',
  'wrapLock("toggleExpiryDone",a=>"expDone_"+a[0],1200,5000);',
  'const SKIP_OC=["go(","open","close","toggle","select","trigger","expCal","setRecord","setAdmin","setShelf","edShelf","applyAndSave","moveTask","shiftCheck","pollChat"];',
  'const SKIP_CLS=["rs-btn","tab","wd-chip","wf-chip","shelf-col-btn","ori-btn","ed-rc-btn","ui-scale-btn","font-scale-btn","bulk-chk","exp-cal-day","tile"];',
  'document.addEventListener("click",function(ev){const btn=ev.target&&ev.target.closest?ev.target.closest("button"):null;if(!btn)return;if(btn.dataset.v410Busy==="1"){ev.preventDefault();ev.stopImmediatePropagation();return;}if(SKIP_CLS.some(c=>btn.classList.contains(c)))return;const oc=String(btn.getAttribute("onclick")||"");if(SKIP_OC.some(p=>oc.indexOf(p)===0))return;const isAction=btn.classList.contains("btn")||btn.classList.contains("btn-att-big")||btn.id==="editorModalSaveBtn"||btn.id==="clockOutConfirmOkBtn"||btn.id==="hoQuickConfirmAllBtn";if(!isAction)return;btn.dataset.v410Busy="1";btn.classList.add("btn-busy-lock");setTimeout(()=>{delete btn.dataset.v410Busy;btn.classList.remove("btn-busy-lock");},1300);},true);',
  'const _oUB=window.updateHomeBadges;if(typeof _oUB==="function"){window.updateHomeBadges=function(){const r=_oUB.apply(this,arguments);const bt=document.getElementById("badgeTasks");if(bt&&(!DB.tasks||!DB.tasks.length))bt.style.display="none";const unc=typeof getUnconfirmedHandoverCount==="function"?getUnconfirmedHandoverCount():0;const bh=document.getElementById("badgeHandover");if(bh){bh.style.display=unc>0?"inline-block":"none";bh.textContent="미확인 "+unc;}const kc=document.getElementById("kpiUnreadChat");if(kc)kc.textContent=unc+"건";if(typeof updateHudHandoverBtn==="function")updateHudHandoverBtn(unc);return r;};}',
  '})();</script>',
])
if 'id="v410-script"' not in h:
    h = h.replace("</body>", SNIP + "\n</body>", 1)
open(hp, "w", encoding="utf-8").write(h)
print("v4.1.0 double-tap lock & badge sync fix applied successfully.")

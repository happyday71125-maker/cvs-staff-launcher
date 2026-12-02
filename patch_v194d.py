import os,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1)
sp=lambda t,a,b,n:t[:t.index(a)]+n+t[t.index(b,t.index(a)+len(a))+len(b):]
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=sp(s,'t => curre',' "공통"','t => (admin&&currentShiftFilter==="공통")?t.shift==="공통":(currentShiftFilter==="전체"||t.shift===currentShiftFilter||t.shift==="공통")')
n="function getBaseCash(){const r=DB.settings?DB.settings.baseCash:undefined,n=Number(r);return(r===undefined||r===null||r===''||isNaN(n)||n<0)?150000:n;}\nfunction renderCashScreen(){"
n+='\n  const base=getBaseCash();'
s=sp(s,'function renderCashS','000);',n)
n="const bI=document.getElementById('baseCashInput');let base=getBaseCash();if(bI){const rs=String(bI.value||'').trim();base=rs===''?0:Math.max(0,parseInt(rs,10)||0);}\n  const diff=su"
n+='m-base;'
s=sp(s,'const base ','base;',n)
n="function onBaseCashInlineChange(){recalcCash();} function commitBaseCash(){const el=document.getElementById('baseCashInput');if(!el)return;const rs=String(el.value||'').trim(),v=rs"
n+="===''?0:Math.max(0,parseInt(rs,10)||0);el.value=String(v);if(DB.settings.baseCash!==v){DB.settings.baseCash=v;saveDB();}recalcCash();}"
s=sp(s,'function onB',');\n}',n)
s=sp(s,'function submitC','al();','function submitCashLog(){if(!currentUser)return openLoginModal();commitBaseCash();')
s=sp(s,'type: diff','재차액",','type: diff === 0 ? "시재점검" : "시재차액", targetWorker: "ALL", targetDate: todayStr(),')
s=sp(s,'function syncN','g() {',"let _bgS=''; function syncNativeBgConfig(){")
s=rp(s,'window.AndroidBridge.updateBgSyncConfig(JSON.stringify(cfg));','const cs=JSON.stringify(cfg);if(cs===_bgS)return;_bgS=cs;window.AndroidBridge.updateBgSyncConfig(cs);')
s=sp(s,'defaultShift: S','오픈"),','defaultShift: String(u.role||"staff")==="admin"?String(u.defaultShift||"오픈"):normShift(u.defaultShift),')
open(p,"w",encoding="utf-8").write(s)
print("194d ok")

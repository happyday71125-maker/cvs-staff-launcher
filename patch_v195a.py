import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
p=os.path.join(R,"app/build.gradle")
g=open(p,encoding="utf-8").read()
g=re.sub(r'versionName\s+"[^"]+"','versionName "1.9.5"',re.sub(r"versionCode\s+\d+","versionCode 18",g))
open(p,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
k=open(p,encoding="utf-8").read().replace('"1.9.4 (Build 17)"','"1.9.5 (Build 18)"')
open(p,"w",encoding="utf-8").write(k)
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError(o[:30]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'Web Preview 1.9.4','Web Preview 1.9.5')
n='.hud-top{align-items:center;gap:6px;}.hud-clock-wrap{white-space:nowrap;flex-shrink:0;}.hud-sys{white-space:nowrap;flex-shrink:0;}.hud-ho-btn{display:inline-flex;align-items:c'
n+='enter;gap:4px;padding:4px 8px;border-radius:999px;border:1px solid rgba(255,255,255,0.4);background:rgba(255,255,255,0.18);color:#fff;font-size:11.5px;font-weight:800;cursor:p'
n+='ointer;white-space:nowrap;flex-shrink:0;}.hud-ho-btn.has-new{background:#FEF3C7;color:#92400E;border-color:#F59E0B;}.hud-ho-cnt{display:inline-flex;align-items:center;justify-'
n+='content:center;min-width:17px;height:17px;padding:0 5px;border-radius:999px;font-size:10.5px;font-weight:900;background:rgba(0,0,0,0.28);color:#fff;}.hud-ho-btn.has-new .hud-h'
n+='o-cnt{background:#DC2626;color:#fff;}\n  .hud-sys {'
s=rp(s,'.hud-sys {',n)
n='<button type="button" id="hudHandoverBtn" class="hud-ho-btn" onclick="openHandoverQuickPopup()"><span>📝 인수인계</span><span id="hudHandoverCnt" class="hud-ho-cnt">0</span></butto'
n+='n>\n    <div class="hud-sys">'
s=rp(s,'<div class="hud-sys">',n)
n='<div class="modal-bg" id="handoverQuickModal" onclick="if(event.target===this)closeHandoverQuickPopup()"><div class="modal"><div style="display:flex;justify-content:space-betw'
n+='een;align-items:center;margin-bottom:8px;"><h3 style="margin:0;font-size:16px;" id="hoQuickTitle">📝 인수인계 알림</h3><button type="button" class="btn-xs" onclick="closeHandoverQuic'
n+='kPopup()">✕</button></div><div id="hoQuickBody" style="max-height:52vh;overflow-y:auto;border-top:1px solid var(--border);border-bottom:1px solid var(--border);margin-bottom:1'
n+='0px;"></div><div class="row"><button type="button" id="hoQuickConfirmAllBtn" class="btn" onclick="confirmAllHandoverQuick()">✅ 전체 확인</button><button type="button" class="btn b'
n+='tn-outline" onclick="closeHandoverQuickPopup();go(\'handover\')">전체보기·작성</button></div></div></div>\n<!-- 로그인 모달 -->'
s=rp(s,'<!-- 로그인 모달 -->',n)
open(p,"w",encoding="utf-8").write(s)
print("195a ok")

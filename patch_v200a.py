import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
p=os.path.join(R,"app/build.gradle")
g=open(p,encoding="utf-8").read()
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.0.0"',re.sub(r"versionCode\s+\d+","versionCode 23",g))
open(p,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
k=open(p,encoding="utf-8").read().replace('"1.9.9 (Build 22)"','"2.0.0 (Build 23)"')
open(p,"w",encoding="utf-8").write(k)
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:40]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'Web Preview 1.9.9','Web Preview 2.0.0')
n='.hero-2col{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:0 0 12px 0;}.hero-card{background:#fff;border:1.5px solid #E2E8F0;border-radius:16px;padd'
n+='ing:12px 12px 11px;box-shadow:0 2px 8px rgba(15,23,42,0.06);cursor:pointer;display:flex;flex-direction:column;gap:6px;min-width:0;}.hero-card.task-card{border-color:#86EFAC;ba'
n+='ckground:linear-gradient(180deg,#F0FDF4 0%,#FFFFFF 65%);}.hero-card.ho-card{border-color:#FCD34D;background:linear-gradient(180deg,#FFFBEB 0%,#FFFFFF 65%);}.hero-head{display:'
n+='flex;justify-content:space-between;align-items:center;gap:4px;}.hero-title{font-size:14.5px;font-weight:900;color:#0F172A;white-space:nowrap;}.hero-badge{font-size:11px;font-w'
n+='eight:900;padding:2px 7px;border-radius:999px;background:#DC2626;color:#fff;white-space:nowrap;}.hero-badge.ok{background:#16A34A;}.hero-list{display:flex;flex-direction:colum'
n+='n;gap:4px;min-height:42px;}.hero-item{font-size:12px;color:#334155;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;background:rgba(255,255,255,0.85);'
n+='padding:3px 6px;border-radius:6px;border:1px solid rgba(15,23,42,0.06);}.hero-foot{font-size:11px;font-weight:800;color:#64748B;text-align:right;}.wd-bar{display:flex;gap:5px;'
n+='flex-wrap:wrap;margin-bottom:10px;}.wd-chip{border:1px solid #CBD5E1;background:#F8FAFC;color:#334155;border-radius:999px;padding:5px 9px;font-size:12px;font-weight:800;cursor'
n+=':pointer;}.wd-chip.active{background:var(--primary);color:#fff;border-color:var(--primary);}#hudHandoverBtn{display:none!important;}[data-tile-id="chat"]{display:none!importan'
n+='t;}\n  .hud-sys {'
s=rp(s,'.hud-sys {',n)
s=rp(s,'<div class="admin-kpi-item" onclick="go(\'chat\')">\n      <div class="admin-kpi-val" id="kpiUnreadChat" style="color:#DC2626;">0건</div>\n      <div class="admin-kpi-lbl">💬 미읽음 톡</div>','<div class="admin-kpi-item" onclick="openHandoverQuickPopup()">\n      <div class="admin-kpi-val" id="kpiUnreadChat" style="color:#DC2626;">0건</div>\n      <div class="admin-kpi-lbl">📝 미확인 전달</div>')
n='<div id="homeHeroCards" class="hero-2col"><div class="hero-card task-card" onclick="go(\'checklist\')"><div class="hero-head"><span class="hero-title">📸 오늘 업무</span><span id="he'
n+='roTaskBadge" class="hero-badge ok">완료</span></div><div id="heroTaskList" class="hero-list"><div class="hero-item">업무 확인 중...</div></div><div class="hero-foot">업무 체크·사진 ›</div>'
n+='</div><div class="hero-card ho-card" onclick="openHandoverQuickPopup()"><div class="hero-head"><span class="hero-title">📝 인수인계</span><span id="heroHoBadge" class="hero-badge o'
n+='k">0건</span></div><div id="heroHoList" class="hero-list"><div class="hero-item">전달사항 확인 중...</div></div><div class="hero-foot">팝업 확인·작성 ›</div></div></div>\n  <div id="staffNex'
n+='tTaskCard" style="display:none!important;"'
s=rp(s,'<div id="staffNextTaskCard"',n)
n='<div style="margin-bottom:8px;"><label>요일별 정리 태그 (발주요일 등 · 선택)</label><select id="handoverTargetWeekday" class="input" style="margin:0;"><option value="">요일 미지정</option><optio'
n+='n value="월">📅 월요일</option><option value="화">📅 화요일</option><option value="수">📅 수요일</option><option value="목">📅 목요일</option><option value="금">📅 금요일</option><option value="토">📅 토'
n+='요일</option><option value="일">📅 일요일</option></select></div>\n    <textarea id="handoverText"'
s=rp(s,'<textarea id="handoverText"',n)
n='<h3 style="margin-top:0;">최근 전달사항</h3>\n    <div id="adminHandoverWeekdayBar" class="wd-bar" style="display:none;"></div>'
s=rp(s,'<h3 style="margin-top:0;">최근 전달사항</h3>',n)
open(p,"w",encoding="utf-8").write(s)
print("200a ok")

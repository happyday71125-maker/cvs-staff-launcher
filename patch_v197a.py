import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
p=os.path.join(R,"app/build.gradle")
g=open(p,encoding="utf-8").read()
g=re.sub(r'versionName\s+"[^"]+"','versionName "1.9.7"',re.sub(r"versionCode\s+\d+","versionCode 20",g))
open(p,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
k=open(p,encoding="utf-8").read().replace('"1.9.6 (Build 19)"','"1.9.7 (Build 20)"').replace("val size = 72","val size = 144").replace("Bitmap.CompressFormat.PNG, 85","Bitmap.CompressFormat.PNG, 100")
open(p,"w",encoding="utf-8").write(k)
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:40]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'Web Preview 1.9.6','Web Preview 1.9.7')
s=rp(s,'grid-template-columns: repeat(4, 1fr); gap: 10px;','grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px;')
s=rp(s,'grid-template-columns: repeat(6, 1fr);','grid-template-columns: repeat(6, minmax(0, 1fr));')
s=rp(s,'background: #F8FAFC; border: 1px solid transparent;','background: #F8FAFC; border: 1px solid transparent; min-width: 0; overflow: hidden;')
s=rp(s,'.app-icon { width: 44px; height: 44px;','.app-icon { width: 48px; height: 48px; image-rendering: -webkit-optimize-contrast;')
s=rp(s,'<div class="modal-bg" id="adminPinConfirmModal">','<div class="modal-bg" id="adminPinConfirmModal" style="z-index:2200;">')
s=rp(s,'onchange="document.getElementById(\'quickAttSubTarget\').style.display=this.value===\'대타\'?\'block\':\'none\';"','onchange="onQuickAttTypeChange(this.value)"')
n='saveBtn.onclick = function(){if(isAdmin()&&typeof requestAdminPinAction==="function"){requestAdminPinAction("🔐 관리자 수정 확인",`[${title}] 변경 사항을 저장하려면 관리자 PIN을 입력해 주세요.`,()=>onSav'
n+='e());}else{onSave();}};'
s=rp(s,'saveBtn.onclick = onSave;',n)
s=rp(s,'onclick="requestAdminPinAction(\'근무기록 수정 확인\', \'관리자 PIN 입력 후 기록을 수정합니다.\', () => openAttendanceEditor(','onclick="openAttendanceEditor(')
n='function deleteAttendance(attId) {\n  if (!isAdmin()) return;\n  if (!window._pinBypass && typeof requestAdminPinAction==="function") return requestAdminPinAction("🔐 근무기록 삭제 확인"'
n+=',"관리자 PIN 입력 시 해당 근무기록이 삭제됩니다.",()=>{window._pinBypass=true;try{deleteAttendance(attId);}finally{window._pinBypass=false;}});'
s=rp(s,'function deleteAttendance(attId) {\n  if (!isAdmin()) return;',n)
open(p,"w",encoding="utf-8").write(s)
print("197a ok")

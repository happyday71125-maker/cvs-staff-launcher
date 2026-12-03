import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 33',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.9.1"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()

# 1. CRITICAL FIX: remove extra closing parenthesis on openAttendanceEditor('${esc(r.id)}')) in renderRecords()
s=s.replace("openAttendanceEditor('${esc(r.id)}'))","openAttendanceEditor('${esc(r.id)}')")
s=re.sub(r'openAttendanceEditor\(([^)]+)\)\)',r'openAttendanceEditor(\1)',s)

# 2. CRITICAL FIX: use requestAdminPinAction (not boolean verifyAdminPin) for deleteHandover & deleteRecurringOrder
s=s.replace(
    'if (admin && typeof verifyAdminPin === "function") {\n    verifyAdminPin("전달사항 삭제", doDel);',
    'if (admin && typeof requestAdminPinAction === "function") {\n    requestAdminPinAction("🔐 관리자 비밀번호 확인", "전달사항을 삭제하려면 관리자 PIN을 입력해 주세요.", doDel);'
)
s=s.replace(
    'if(typeof verifyAdminPin==="function")verifyAdminPin("자동 발주 항목 삭제",fn);',
    'if(typeof requestAdminPinAction==="function")requestAdminPinAction("🔐 관리자 비밀번호 확인","자동 발주 항목을 삭제하려면 관리자 PIN을 입력해 주세요.",fn);'
)

open(p,"w",encoding="utf-8").write(s)
print("291 fix ok")

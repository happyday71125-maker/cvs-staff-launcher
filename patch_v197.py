import os,re,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else "."
D=os.path.dirname(os.path.abspath(__file__))
subprocess.check_call([sys.executable,os.path.join(D,"patch_v197a.py"),R])
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:40]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
n='function onQuickAttTypeChange(val){const subEl=document.getElementById("quickAttSubTarget");if(subEl)subEl.style.display=(val==="대타"||val==="연장")?"block":"none";if(val!=="연장")'
n+='return;if(!currentUser)return openLoginModal();const active=getActiveShiftRecord();if(!active)return;const ok=confirm("현재 진행 중인 근무를 자동으로 퇴근 처리하고,\\n대타(연장근무)로 바로 출근하시겠습니까?");con'
n+='st typeEl=document.getElementById("quickAttType");if(!ok){if(typeEl)typeEl.value="정규";if(subEl)subEl.style.display="none";return;}const rawNow=nowTimeStr(),stdNow=normalizeOnT'
n+='heHour(rawNow);active.rawClockOut=rawNow;active.clockOut=stdNow;active.hours=calcWorkHours(active.clockIn,active.clockOut);const noteEl=document.getElementById("quickAttNote")'
n+=',rawNote=noteEl?noteEl.value.trim():"",subTarget=subEl?subEl.value:"",today=todayStr();const newRec={id:"att_"+(Date.now()+1),date:today,dayOfWeek:getDayOfWeekKor(today),worke'
n+='rName:currentUser.name,type:"대타",subTarget:subTarget,clockIn:stdNow,clockOut:"",rawClockIn:rawNow,rawClockOut:"",hours:0,note:rawNote?("연장근무 · "+rawNote):"연장근무"};DB.attendance'
n+='.unshift(newRec);if(noteEl)noteEl.value="";if(typeEl)typeEl.value="정규";if(subEl)subEl.style.display="none";const optBox=document.getElementById("staffQuickAttOpts");if(optBox)'
n+='optBox.style.display="none";saveDB();syncTableToGoogle("Attendance",DB.attendance).catch(()=>{});updateHomeBadges();notify(`✅ 기존 근무(${active.clockIn}~${stdNow}) 자동 퇴근 후 대타(연장근'
n+='무) 출근 완료!`);}\nfunction quickStaffClockIn() {'
s=rp(s,'function quickStaffClockIn() {',n)
n='const rawType = typeEl ? typeEl.value : "정규";\n  const type = rawType === "연장" ? "대타" : rawType;\n  const subTarget = ((rawType === "대타" || rawType === "연장") && subEl) ? subEl.v'
n+='alue : "";\n  const rawNote = noteEl ? noteEl.value.trim() : "";\n  const note = rawType === "연장" ? (rawNote ? ("연장근무 · " + rawNote) : "연장근무") : rawNote;'
s=rp(s,'const type = typeEl ? typeEl.value : "정규";\n  const subTarget = (type === "대타" && subEl) ? subEl.value : "";\n  const note = noteEl ? noteEl.value.trim() : "";',n)
open(p,"w",encoding="utf-8").write(s)
print("197 main ok")

import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
p=os.path.join(R,"app/build.gradle")
g=open(p,encoding="utf-8").read()
g=re.sub(r'versionName\s+"[^"]+"','versionName "1.9.8"',re.sub(r"versionCode\s+\d+","versionCode 21",g))
open(p,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
k=open(p,encoding="utf-8").read().replace('"1.9.7 (Build 20)"','"1.9.8 (Build 21)"')
open(p,"w",encoding="utf-8").write(k)
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:40]))
sp=lambda t,a,b,n:t[:t.index(a)]+n+t[t.index(b,t.index(a)+len(a))+len(b):]
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'Web Preview 1.9.7','Web Preview 1.9.8')
n='<div class="modal-bg" id="overtimeModal" onclick="if(event.target===this)closeOvertimeModal()"><div class="modal"><h3 style="margin-top:0;">⏰ 대타(연장근무) 전환</h3><p style="font-si'
n+='ze:13px;color:var(--muted);margin:0 0 10px;">현재 진행 중인 근무를 자동 퇴근 처리하고, 바로 대타(연장근무)로 출근합니다.</p><label>누구 타임 대타/연장인가요? (선택)</label><select id="otSubTarget" class="input"></select'
n+='><label>연장 메모 (선택)</label><input id="otMemo" class="input" placeholder="예: 야간 대타 2시간 연장" /><div class="row" style="margin-top:8px;"><button type="button" class="btn btn-gray" '
n+='onclick="closeOvertimeModal()">취소</button><button type="button" class="btn" onclick="confirmOvertimeSwitch()">✅ 퇴근 후 연장 출근</button></div></div></div>\n<!-- 로그인 모달 -->'
s=rp(s,'<!-- 로그인 모달 -->',n)
n='window.handleAndroidBack = function() {\n  if (document.getElementById("overtimeModal") && document.getElementById("overtimeModal").classList.contains("open")) { closeOvertimeM'
n+='odal(); return true; }'
s=rp(s,'window.handleAndroidBack = function() {',n)
n='function openOvertimeModal(){const sel=document.getElementById("otSubTarget"),me=currentUser?currentUser.name:"";if(sel)sel.innerHTML=\'<option value="">선택 안 함 (일반 연장)</option>'
n+='\'+(DB.users||[]).filter(u=>u.active&&u.role!=="admin"&&u.name!==me).map(u=>`<option value="${esc(u.name)}">${esc(u.name)} (${esc(normShift(u.defaultShift))})</option>`).join("'
n+='");const nEl=document.getElementById("quickAttNote"),mEl=document.getElementById("otMemo");if(mEl)mEl.value=nEl?nEl.value.trim():"";document.getElementById("overtimeModal").cl'
n+='assList.add("open");}\nfunction closeOvertimeModal(){const m=document.getElementById("overtimeModal");if(m)m.classList.remove("open");const t=document.getElementById("quickAttT'
n+='ype"),s=document.getElementById("quickAttSubTarget");if(t)t.value="정규";if(s)s.style.display="none";}\nfunction confirmOvertimeSwitch(){if(!currentUser)return openLoginModal();c'
n+='onst active=getActiveShiftRecord();if(!active){closeOvertimeModal();return notify("진행 중인 근무가 없습니다.");}const rawNow=nowTimeStr(),stdNow=normalizeOnTheHour(rawNow);active.rawClo'
n+='ckOut=rawNow;active.clockOut=stdNow;active.hours=calcWorkHours(active.clockIn,active.clockOut);const subTarget=(document.getElementById("otSubTarget")||{}).value||"",rawNote=('
n+='(document.getElementById("otMemo")||{}).value||"").trim(),today=todayStr();const newRec={id:"att_"+(Date.now()+1),date:today,dayOfWeek:getDayOfWeekKor(today),workerName:curren'
n+='tUser.name,type:"대타",subTarget:subTarget,clockIn:stdNow,clockOut:"",rawClockIn:rawNow,rawClockOut:"",hours:0,note:rawNote?("연장근무 · "+rawNote):"연장근무"};DB.attendance.unshift(new'
n+='Rec);const nEl=document.getElementById("quickAttNote");if(nEl)nEl.value="";const optBox=document.getElementById("staffQuickAttOpts");if(optBox)optBox.style.display="none";clos'
n+='eOvertimeModal();saveDB();syncTableToGoogle("Attendance",DB.attendance).catch(()=>{});updateHomeBadges();notify(`✅ 기존 근무(${active.clockIn}~${stdNow}) 자동 퇴근 후 ${subTarget?subTa'
n+='rget+" 대타(연장)":"대타(연장근무)"} 출근 완료!`);}\nfunction onQuickAttTypeChange(val){const subEl=document.getElementById("quickAttSubTarget");if(subEl)subEl.style.display=(val==="대타"||val'
n+='==="연장")?"block":"none";if(val!=="연장")return;if(!currentUser)return openLoginModal();if(getActiveShiftRecord())openOvertimeModal();}'
s=sp(s,'function onQuickAttTypeChange(val){','출근 완료!`);}',n)
open(p,"w",encoding="utf-8").write(s)
print("198a ok")

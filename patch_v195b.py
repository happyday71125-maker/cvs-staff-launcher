import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError(o[:30]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
n='function getUnconfirmedHandoverCount(){return(DB.handover||[]).filter(h=>!h.confirmedBy&&(typeof isHandoverRelevantForCurrentUser!=="function"||isHandoverRelevantForCurrentUse'
n+='r(h,true))).length;}\nfunction updateHudHandoverBtn(cnt){const b=document.getElementById("hudHandoverBtn"),c=document.getElementById("hudHandoverCnt");if(!b||!c)return;const n='
n+='typeof cnt==="number"?cnt:getUnconfirmedHandoverCount();b.style.display=(currentScreen==="home")?"inline-flex":"none";c.textContent=n>99?"99+":String(n);b.classList.toggle("ha'
n+='s-new",n>0);}\nfunction openHandoverQuickPopup(){if(!currentUser)return openLoginModal();const all=(DB.handover||[]).filter(h=>isHandoverRelevantForCurrentUser(h,false));const '
n+='un=all.filter(h=>!h.confirmedBy&&isHandoverRelevantForCurrentUser(h,true));const dn=all.filter(h=>h.confirmedBy).slice(0,5);const t=document.getElementById("hoQuickTitle"),b=d'
n+='ocument.getElementById("hoQuickBody"),ca=document.getElementById("hoQuickConfirmAllBtn");if(t)t.textContent=un.length?`📝 미확인 인수인계 (${un.length}건)`:`📝 인수인계 · 전달사항`;if(ca)ca.sty'
n+='le.display=un.length?"inline-block":"none";let htm=un.length?un.map(h=>`<div style="padding:10px 4px;border-bottom:1px solid var(--border);background:#FFFBEB;"><div style="dis'
n+='play:flex;justify-content:space-between;align-items:center;gap:6px;"><div><span class="badge" style="background:${h.type===\'소모품부족\'?\'var(--danger)\':\'var(--primary)\'};">${esc(h.'
n+='type)}</span> ${formatHandoverTargetBadge(h)}</div><button type="button" class="btn-xs" onclick="confirmHandoverQuickOne(\'${esc(h.id)}\')">✅ 확인</button></div><div style="font-s'
n+='ize:11.5px;color:var(--muted);margin-top:3px;">${esc(h.createdAt)} · ${esc(h.author)}</div><div style="font-size:14px;font-weight:700;margin-top:4px;line-height:1.45;">${esc(h'
n+='.content)}</div></div>`).join(""):"<div style=\'padding:14px 6px;text-align:center;color:var(--muted);font-size:13px;\'>현재 미확인 인수인계가 없습니다.</div>";if(dn.length)htm+="<div style=\''
n+='font-size:12px;font-weight:800;color:var(--muted);padding:8px 4px 4px;\'>최근 확인 완료</div>"+dn.map(h=>`<div style="padding:8px 4px;border-bottom:1px solid var(--border);opacity:0.'
n+='75;"><span class="badge" style="background:#64748B;">${esc(h.type)}</span> <span style="font-size:11.5px;color:var(--muted);">${esc(h.createdAt)} · ${esc(h.author)}</span><div'
n+=' style="font-size:13px;margin-top:3px;">${esc(h.content)}</div><div style="font-size:11px;color:#16A34A;margin-top:2px;">✓ ${esc(h.confirmedBy)}</div></div>`).join("");if(b)b.'
n+='innerHTML=htm;document.getElementById("handoverQuickModal").classList.add("open");}\nfunction closeHandoverQuickPopup(){const m=document.getElementById("handoverQuickModal");if'
n+='(m)m.classList.remove("open");}\nfunction confirmHandoverQuickOne(id){confirmHandover(id);openHandoverQuickPopup();}\nfunction confirmAllHandoverQuick(){confirmAllBriefing();clo'
n+='seHandoverQuickPopup();}\nfunction updateHomeBadges() {'
s=rp(s,'function updateHomeBadges() {',n)
s=rp(s,'badgeHandover.textContent = "미확인 " + unconfirmed;\n  }','badgeHandover.textContent = "미확인 " + unconfirmed;\n  }\n  updateHudHandoverBtn(unconfirmed);')
open(p,"w",encoding="utf-8").write(s)
print("195b ok")

import os,re,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else "."
D=os.path.dirname(os.path.abspath(__file__))
subprocess.check_call([sys.executable,os.path.join(D,"patch_v198a.py"),R])
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:40]))
sp=lambda t,a,b,n:t[:t.index(a)]+n+t[t.index(b,t.index(a)+len(a))+len(b):]
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=rp(s,'function openChatScreen() {\n  pruneLocalChatMessages();','function openChatScreen() {\n  _cSig="";\n  pruneLocalChatMessages();')
s=rp(s,'renderChatRoomBar();\n  renderChatMessages();\n  pollChatFromGoogle(true);','renderChatRoomBar();\n  renderChatMessages(true);\n  pollChatFromGoogle(true);')
s=rp(s,"const _ns=roomId+'|'+msgs.map","const _ns=(currentUser?currentUser.id:'')+'|'+roomId+'|'+msgs.map")
n='renderChatMessages(true); const d=document.getElementById("chatDiagBanner"); if(!DB.gasUrl){if(d){d.style.display="block";d.innerHTML="💡 구글 연동 URL을 설정하면 다른 기기와 대화가 연동됩니다.";}re'
n+='turn;} pushSingleRow("Chat_Messages",msg).then(r=>{if(r&&r.ok){if(d)d.style.display="none";setTimeout(()=>pollChatFromGoogle(true),600);}else{setTimeout(()=>pushSingleRow("Cha'
n+='t_Messages",msg).then(r2=>{if(r2&&r2.ok){if(d)d.style.display="none";setTimeout(()=>pollChatFromGoogle(true),600);}else{if(d){d.style.display="block";d.innerHTML="⚠️ 메시지 서버 전송'
n+=' 실패 — 인터넷 연결 또는 Apps Script 새 버전 배포를 확인해 주세요.";}notify("메시지 전송 실패: 서버 연동 확인 필요");}}),1200);}});'
s=sp(s,'renderChatMessages(true); const d=','1000);});',n)
n='let _pBusy=false; async function pollChatFromGoogle(silent){if(!DB.gasUrl){if(!silent)notify("연동 URL을 먼저 등록하세요.");return;}if(_pBusy&&silent)return;_pBusy=true;try{const res=aw'
n+='ait fetch(DB.gasUrl+(DB.gasUrl.includes("?")?"&":"?")+"action=getChat&_t="+Date.now(),{redirect:"follow"});const j=await res.json();if(j&&j.status==="ok"&&Array.isArray(j.Chat'
n+='_Messages)){const d=document.getElementById("chatDiagBanner");if(d)d.style.display="none";const os=(DB.chatMessages||[]).map(m=>m.id+":"+(m.text||"")+":"+(m.photoUrl||"")).joi'
n+='n("|"),mp={};j.Chat_Messages.forEach(r=>{const m=normChat(r);if(m&&m.id)mp[m.id]=m;});(DB.chatMessages||[]).forEach(r=>{const m=normChat(r);if(m&&m.id&&!mp[m.id]&&Date.now()-N'
n+='umber(m.timestampMs||0)<90000)mp[m.id]=m;});const nx=Object.values(mp).sort((a,b)=>Number(a.timestampMs||0)-Number(b.timestampMs||0));if(nx.map(m=>m.id+":"+(m.text||"")+":"+(m'
n+='.photoUrl||"")).join("|")!==os){DB.chatMessages=nx;pruneLocalChatMessages();saveDB();if(currentScreen==="chat"){markChatAsRead();renderChatMessages(true);}else updateChatBadge'
n+='();}if(!silent)notify("최신 대화를 불러왔습니다.");}}catch(e){if(!silent)notify("대화 불러오기 실패");}finally{_pBusy=false;}}'
s=sp(s,'let _pBusy=false; async function pollChatFromGoogle','_pBusy=false;}}',n)
n='async function pushSingleRow(sheet,data){if(!DB.gasUrl)return{ok:false};try{const r=await fetch(DB.gasUrl,{method:"POST",redirect:"follow",headers:{"Content-Type":"text/plain;'
n+='charset=utf-8"},body:JSON.stringify({action:"appendRow",sheet,data})});const txt=await r.text();try{const j=JSON.parse(txt);return{ok:Boolean(j&&j.status==="ok")};}catch(_){re'
n+='turn{ok:r.ok&&txt.includes("ok")};}}catch(e){return{ok:false};}}'
s=sp(s,'async function pushSingleRow(sheet,data){','{ok:false};}}',n)
open(p,"w",encoding="utf-8").write(s)
print("198 main ok")

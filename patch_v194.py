import os,sys,subprocess
R=sys.argv[1] if len(sys.argv)>1 else "."
D=os.path.dirname(os.path.abspath(__file__))
for f in ("a","b","c","d","e"): subprocess.check_call([sys.executable,os.path.join(D,f"patch_v194{f}.py"),R])
rp=lambda t,o,n:t.replace(o,n,1)
sp=lambda t,a,b,n:t[:t.index(a)]+n+t[t.index(b,t.index(a)+len(a))+len(b):]
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
n='renderChatMessages(true); const d=document.getElementById("chatDiagBanner"); if(!DB.gasUrl){if(d){d.style.display="block";d.innerHTML="💡 구글 연동 URL을 설정하면 다른 기기와 대화가 연동됩니다.";}return;'
n+='} pushSingleRow("Chat_Messages",msg).then(()=>{if(d)d.style.display="none";setTimeout(()=>pollChatFromGoogle(true),1000);});'
s=sp(s,'renderChatMessages();\n  c','00);',n)
n='let _pBusy=false; async function pollChatFromGoogle(silent){if(!DB.gasUrl){if(!silent)notify("연동 URL을 먼저 등록하세요.");return;}if(_pBusy&&silent)return;_pBusy=true;try{const res=await f'
n+='etch(DB.gasUrl+(DB.gasUrl.includes("?")?"&":"?")+"action=getChat&_t="+Date.now()),j=await res.json();if(j&&j.status==="ok"&&Array.isArray(j.Chat_Messages)){const d=document.getElem'
n+='entById("chatDiagBanner");if(d)d.style.display="none";const os=(DB.chatMessages||[]).map(m=>m.id+m.text).join("|"),mp={};j.Chat_Messages.forEach(r=>{const m=normChat(r);if(m&&m.id)'
n+='mp[m.id]=m;});(DB.chatMessages||[]).forEach(r=>{const m=normChat(r);if(m&&m.id&&!mp[m.id]&&Date.now()-Number(m.timestampMs||0)<45000)mp[m.id]=m;});const nx=Object.values(mp).sort(('
n+='a,b)=>Number(a.timestampMs||0)-Number(b.timestampMs||0));if(nx.map(m=>m.id+m.text).join("|")!==os){DB.chatMessages=nx;pruneLocalChatMessages();saveDB();if(currentScreen==="chat"){m'
n+='arkChatAsRead();renderChatMessages(false);}else updateChatBadge();}if(!silent)notify("최신 대화를 불러왔습니다.");}}catch(e){if(!silent)notify("대화 불러오기 실패");}finally{_pBusy=false;}}'
s=sp(s,'async function po',' }\n}',n)
n='async function pushSingleRow(sheet,data){if(!DB.gasUrl)return{ok:false};try{const r=await fetch(DB.gasUrl,{method:"POST",body:JSON.stringify({action:"appendRow",sheet,data})});retu'
n+='rn{ok:r.ok};}catch(e){return{ok:false};}}'
s=sp(s,'async function pus',' }\n}',n)
open(p,"w",encoding="utf-8").write(s)
print("194 main ok")

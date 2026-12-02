import os,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1)
sp=lambda t,a,b,n:t[:t.index(a)]+n+t[t.index(b,t.index(a)+len(a))+len(b):]
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
s=sp(s,'DB.chatMessages = j','ages;','DB.chatMessages = json.Chat_Messages.map(normChat).filter(Boolean);')
n='<label>기본 근무조</label><select id="edUserShift">${getShiftCategories().map(sh=>`<option value="${esc(sh)}" ${normShift(shiftVal)===sh?"selected":""}>${esc(sh)}</option>`).join("")}</'
n+='select></div>'
s=sp(s,'<label>기본 ','div>',n)
n='if(adminTab==="users"){if(typeof window._adminUserSearch==="undefined")window._adminUserSearch="";if(typeof window._adminUserFilter==="undefined")window._adminUserFilter="전체";if(ty'
n+='peof window._adminShowHiddenUsers==="undefined")window._adminShowHiddenUsers=false;const cats=getShiftCategories();'
s=sp(s,'if (adminTab === "u','간"];',n)
n='oninput="window._adminUserSearch=this.value;clearTimeout(window._aT);window._aT=setTimeout(()=>{renderAdmin();const el=document.getElementById(\'adminUserSearchInput\');if(el){el.foc'
n+='us();el.setSelectionRange(el.value.length,el.value.length);}},320);"'
s=sp(s,'oninput="w','0);"',n)
n='function getMessageRoomId(r){const m=normChat(r);if(!m)return "";const id=String(m.id||"");if(id.startsWith("msg__"))return id.split("__")[1]||"ALL";if(m.roomId)return String(m.roo'
n+='mId);if(m.senderRole!=="admin"&&m.senderId)return String(m.senderId);return "ALL";}'
s=sp(s,'function getMe','";\n}',n)
s=rp(s,'function renderChatMessages() {',"let _cSig='';\nfunction renderChatMessages(force) {")
n="const msgs = (DB.chatMessages || []).map(normChat).filter(m => { if(!m)return false; const r=getMessageRoomId(m); return r===roomId||r==='ALL'; }); const _ns=roomId+'|'+msgs.map(m="
n+=">m.id+':'+m.text+':'+(m.photoUrl||'')).join(','); if(!force&&_ns===_cSig&&box.children.length>0)return; _cSig=_ns;\n  const _unused = []"
s=sp(s,'const msgs','omId)',n)
s=sp(s,'.sort((a, b) => N',' 0));','; msgs.sort((a, b) => Number(a.timestampMs || 0) - Number(b.timestampMs || 0));')
s=sp(s,'id: "msg_"','000),','id: "msg__" + roomId + "__" + now + "_" + Math.floor(Math.random() * 1000),')
open(p,"w",encoding="utf-8").write(s)
print("194e ok")

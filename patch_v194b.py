import os, sys
R = sys.argv[1] if len(sys.argv) > 1 else "."
rp = lambda t, o, n: t.replace(o, n, 1)
sp = lambda t, a, b, n: t[:t.index(a)] + n + t[t.index(b, t.index(a)+len(a))+len(b):]
p = os.path.join(R, "app/src/main/assets/www/index.html")
s = open(p, encoding="utf-8").read()
a = 'if (!Array.isArray(merged.settings.shiftCategories)'
b = '["오픈", "미들", "야간"];'
n = 'merged.settings.shiftCategories=(Array.isArray(merged.settings.shiftCate'
n += 'gories)?merged.settings.shiftCategories:[]).filter(c=>c&&c!=="공통"&&c!=="'
n += '전체");if(!merged.settings.shiftCategories.length)merged.settings.shiftCat'
n += 'egories=["오픈","미들","야간"];'
s = sp(s, a, b, n)
o = 'let DB = loadDB();'
n = 'function normChat(r){if(!r||typeof r!=="object")return null;let m=Object'
n += '.assign({},r),u=String(m.urgent||""),sr=String(m.senderRole||"");if((u=='
n += '="admin"||u==="staff")&&sr.startsWith("u_"))m={id:m.id||"",createdAt:m.c'
n += 'reatedAt||"",timestampMs:Number(m.timestampMs||0),roomId:String(m.sender'
n += 'Id||""),roomName:String(m.senderName||""),senderId:sr,senderName:String('
n += 'm.text||""),senderRole:u,text:String(m.photoUrl||""),urgent:m.roomId===t'
n += 'rue||String(m.roomId)==="true",photoUrl:(m.roomName&&/^(https?:|data:ima'
n += 'ge|file:)/.test(String(m.roomName)))?String(m.roomName):""};if(m.photoUr'
n += 'l&&!/^(https?:|data:image|file:)/.test(String(m.photoUrl).trim())){if(!m'
n += '.text)m.text=String(m.photoUrl);m.photoUrl="";}if(m.roomId===false||m.ro'
n += 'omId===true||m.roomId==="false"||m.roomId==="true")m.roomId="";return m;'
n += '}\nlet DB = loadDB();\nfunction normShift(sh){const cs=getShiftCategories('
n += '),v=String(sh||"").trim();return(!v||v==="공통"||v==="전체")?(cs[0]||"오픈"):v'
n += ';}\nDB.users=(DB.users||[]).map(u=>u.role==="admin"?u:Object.assign({},u,'
n += '{defaultShift:normShift(u.defaultShift)}));\nDB.chatMessages=(DB.chatMess'
n += 'ages||[]).map(normChat).filter(Boolean);'
s = rp(s, o, n)
o = 'ifn = 'if (dockAtt) dockAtt.style.display = admin ? "flex" : "none"; const dS=d'
n += 'ocument.getElementById("dock-sync"); if(dS)dS.style.display=admin?"none"'
n += ':"flex";'
s = rp(s, o, n)
a = 'function renderLoginFilterBar() {'

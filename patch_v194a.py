import os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else "."
rp = lambda t, o, n: t.replace(o, n, 1) if o in t else (_ for _ in ()).throw(RuntimeError(o[:25]))
sp = lambda t, a, b, n: t[:t.index(a)] + n + t[t.index(b, t.index(a)+len(a))+len(b):]

p = os.path.join(R, "app/build.gradle")
g = open(p, encoding="utf-8").read()
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "1.9.4"', re.sub(r"versionCode\s+\d+", "versionCode 17", g))
open(p, "w", encoding="utf-8").write(g)

p = os.path.join(R, "app/src/main/java/com/cvs/stafflauncher/MainActivity.kt")
k = open(p, encoding="utf-8").read().replace('"1.9.3 (Build 16)"', '"1.9.4 (Build 17)"')
open(p, "w", encoding="utf-8").write(k)

p = os.path.join(R, "app/src/main/assets/www/index.html")
s = re.sub(r"Web Preview 1\.\d+\.\d+", "Web Preview 1.9.4", open(p, encoding="utf-8").read())
s = rp(s, "padding: 6px 10px; border-radius: 12px; min-width: 60px;", "padding: 6px 4px; border-radius: 12px; flex: 1 1 0; min-width: 0; white-space: nowrap;")
s = rp(s, "grid-template-columns: 82px 1fr 96px;", "grid-template-columns: minmax(76px, auto) minmax(84px, 1fr) minmax(88px, auto);")
s = rp(s, ".cash-row input {", ".cash-row > div:first-child, .cash-sub { white-space: nowrap; } .cash-row input { min-width: 0;")
s = rp(s, '<div class="tile-sub">공통·시간대별 인증</div>', '<div class="tile-sub">시간대별 업무 · 사진 인증</div>')
s = rp(s, "setCheckShift('공통', this)\">공통</button>", "setCheckShift('오픈', this)\">오픈</button>")
s = rp(s, 'value="150000" oninput="onBaseCashInlineChange()"', 'value="150000" oninput="recalcCash()" onchange="commitBaseCash()" onblur="commitBaseCash()"')
s = rp(s, 'placeholder="0장/개"', 'placeholder="0"')
s = sp(s, '<div class="chat-input-bar">', 'onclick="sendChatMessage()">전송</button>\n    </div>', '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;"><div style="display:flex;gap:6px;"><button type="button" id="chatUrgentBtn" class="btn-urgent-toggle" onclick="toggleChatUrgentMode()">🚨 긴급</button><button type="button" class="btn btn-outline" style="padding:7px 11px;font-size:13px;" onclick="triggerChatPhotoPicker()">📷 사진</button></div><span id="chatHint" style="font-size:11.5px;color:var(--muted);"></span></div><div class="chat-input-bar"><input type="file" id="chatPhotoInput" accept="image/*" style="display:none;" onchange="handleChatPhotoSelected(event)" /><input id="chatTextInput" class="input" style="margin:0;flex:1;min-width:0;" placeholder="메시지를 입력하세요..." onkeydown="if(event.key===\'Enter\'){event.preventDefault();sendChatMessage();}" /><button type="button" class="btn" style="padding:10px 16px;white-space:nowrap;" onclick="sendChatMessage()">전송</button></div>')
s = rp(s, 'oninput="applyAndSaveUiScale(Number(this.value))"', 'oninput="document.getElementById(\'uiScaleValueLabel\').textContent=this.value+\'%\'" onchange="applyAndSaveUiScale(Number(this.value))"')
open(p, "w", encoding="utf-8").write(s)
print("194a ok")

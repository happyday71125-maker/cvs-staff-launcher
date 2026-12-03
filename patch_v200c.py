import os,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:40]))
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
if "recurringOrders:" not in s:s=rp(s,'  chatLastReadByUser: {},','  chatLastReadByUser: {},\n  recurringOrders: [],')
h='<div id="adminRecurringOrderBox" class="card" style="display:none;border:1.5px solid #99F6E4;background:#F0FDFA;"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;"><h3 style="margin:0;color:#0F766E;">📆 요일별 자동 발주 등록</h3><span class="badge" style="background:#0F766E;">매주/1회 선택</span></div><p style="margin:0 0 8px 0;font-size:12px;color:#475569;">지정한 요일이 되면 오늘 전달사항에 자동 등록됩니다. 매주 반복 체크를 끄면 이번 1회만 등록됩니다.</p><div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:8px;"><select id="recOrderWeekday" style="width:86px;padding:7px;border-radius:8px;border:1px solid #CBD5E1;font-weight:700;"><option value="월">월요일</option><option value="화">화요일</option><option value="수">수요일</option><option value="목">목요일</option><option value="금">금요일</option><option value="토">토요일</option><option value="일">일요일</option></select><input id="recOrderTitle" type="text" placeholder="예: 담배·음료 발주 확인" style="flex:1;min-width:130px;padding:7px 9px;border-radius:8px;border:1px solid #CBD5E1;" /><label style="display:inline-flex;align-items:center;gap:4px;font-size:12px;font-weight:700;color:#0F766E;white-space:nowrap;"><input id="recOrderWeekly" type="checkbox" checked style="width:16px;height:16px;accent-color:#0F766E;" />매주 반복</label><button type="button" class="btn-primary" style="width:auto;padding:7px 12px;background:#0F766E;" onclick="addRecurringOrder()">+ 추가</button></div><div id="recurringOrderList"></div></div>\n  <div class="card">\n    <h3 style="margin-top:0;">최근 전달사항</h3>'
if 'id="adminRecurringOrderBox"' not in s:s=rp(s,'  <div class="card">\n    <h3 style="margin-top:0;">최근 전달사항</h3>',h)
if 'syncTableToGoogle("Recurring_Orders"' not in s:
 s=rp(s,'    await syncTableToGoogle("Handover", DB.handover);','    await syncTableToGoogle("Handover", DB.handover);\n    await syncTableToGoogle("Recurring_Orders", DB.recurringOrders || []);')
 s=rp(s,'    if (Array.isArray(json.Handover) && json.Handover.length) DB.handover = json.Handover;','    if (Array.isArray(json.Handover) && json.Handover.length) DB.handover = json.Handover;\n    if (Array.isArray(json.Recurring_Orders)) DB.recurringOrders = json.Recurring_Orders;\n    if (typeof runRecurringOrderAutoGen === "function") runRecurringOrderAutoGen();')
if 'runRecurringOrderAutoGen()' not in s:
 s=rp(s,'function renderHomeHeroCards(){','function renderHomeHeroCards(){if(typeof runRecurringOrderAutoGen==="function")runRecurringOrderAutoGen();')
 s=rp(s,'  if (wdBar) {','  if (typeof renderRecurringOrders === "function") renderRecurringOrders();\n  if (wdBar) {')
open(p,"w",encoding="utf-8").write(s)
print("200c ui ok")

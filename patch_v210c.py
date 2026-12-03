import os,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
extra_js='''
window._pendingHandoverPhoto = "";
window._lastHoRemindAt = Date.now();
const DEFAULT_QUICK_SUPPLIES = ["🛍️ 비닐봉투","🧾 영수증 용지","🥢 빨대/젓가락","☕ 커피 원두/컵","🍗 튀김 포장지"];
function getQuickSupplies(){return (DB.settings&&Array.isArray(DB.settings.quickSupplies)&&DB.settings.quickSupplies.length)?DB.settings.quickSupplies:DEFAULT_QUICK_SUPPLIES;}
function renderQuickSupplies(){
  const g=document.getElementById("quickSuppliesGrid"),eb=document.getElementById("editSuppliesBtn");
  if(eb) eb.style.display=isAdmin()?"inline-block":"none";
  if(!g) return;
  g.innerHTML=getQuickSupplies().map(label=>{
    const clean=label.replace(/^[^가-힣a-zA-Z0-9]+/,"").trim()||label;
    return `<button class="btn btn-outline" style="flex:1 1 30%;" onclick="reportConsumable('${esc(clean)}')">${esc(label)}</button>`;
  }).join("");
}
function openQuickSuppliesEditor(){
  if(!isAdmin()) return;
  const cur=getQuickSupplies().join("\\n");
  openEditorModal("소모품 원터치 버튼 수정",`<p style="font-size:12px;color:#475569;margin:0 0 6px 0;">한 줄에 하나씩 버튼 이름을 입력하세요. (이모지 포함 가능)</p><textarea id="edSuppliesLines" rows="7" style="width:100%;">${esc(cur)}</textarea>`,function(){
    const lines=(document.getElementById("edSuppliesLines").value||"").split(/\\r?\\n/).map(x=>x.trim()).filter(Boolean);
    if(!lines.length) return notify("최소 1개 이상 입력해 주세요.");
    DB.settings=DB.settings||{};
    DB.settings.quickSupplies=lines;
    saveDB();
    renderQuickSupplies();
    closeEditorModal();
    notify("소모품 원터치 버튼이 저장되었습니다.");
  });
}
function onHandoverTargetChange(){
  const sel=document.getElementById("handoverTargetWorker"),box=document.getElementById("handoverMultiBox");
  if(!sel||!box) return;
  box.style.display=(sel.value==="MULTI")?"block":"none";
  if(sel.value==="MULTI") renderHandoverMultiCheckboxes();
}
function renderHandoverMultiCheckboxes(){
  const box=document.getElementById("handoverMultiBox");
  if(!box) return;
  const staff=(DB.users||[]).filter(u=>u.active&&u.role!=="admin");
  box.innerHTML='<div style="font-size:12px;font-weight:700;color:#0F766E;margin-bottom:5px;">전달할 근무자 선택 (복수 체크 가능)</div><div style="display:flex;flex-wrap:wrap;gap:8px;">'+staff.map(u=>`<label style="display:inline-flex;align-items:center;gap:4px;font-size:13px;"><input type="checkbox" class="ho-multi-chk" value="${esc(u.name)}" style="width:16px;height:16px;" />${esc(u.name)}</label>`).join("")+'</div>';
}
async function uploadMiscPhotoToDrive(b64, prefix){
  if(!DB.gasUrl) return b64;
  try{
    const res=await fetch(DB.gasUrl,{method:"POST",headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify({action:"upload_photo",base64:b64,fileName:prefix+"_"+Date.now()+".jpg"})});
    const j=await res.json();
    if(j&&j.ok&&j.url) return j.url;
  }catch(e){}
  return b64;
}
function onHandoverPhotoPick(ev){
  const f=ev.target&&ev.target.files&&ev.target.files[0]; if(!f) return;
  compressImageFile(f,900,0.72,async b64=>{
    const url=await uploadMiscPhotoToDrive(b64,"handover");
    window._pendingHandoverPhoto=url;
    const im=document.getElementById("handoverPhotoPreview"),w=document.getElementById("handoverPhotoPreviewWrap");
    if(im) im.src=url;
    if(w) w.style.display="inline-flex";
  });
}
function clearHandoverPhoto(){
  window._pendingHandoverPhoto="";
  const inp=document.getElementById("handoverPhotoInput"),w=document.getElementById("handoverPhotoPreviewWrap");
  if(inp) inp.value="";
  if(w) w.style.display="none";
}
function onRulePhotoPick(ev){
  const f=ev.target&&ev.target.files&&ev.target.files[0]; if(!f) return;
  compressImageFile(f,960,0.75,async b64=>{
    const url=await uploadMiscPhotoToDrive(b64,"rule");
    const h=document.getElementById("edRulePhotoUrl"),im=document.getElementById("edRulePhotoPrev");
    if(h) h.value=url;
    if(im){im.src=url;im.style.display="block";}
  });
}
function clearRulePhoto(){
  const h=document.getElementById("edRulePhotoUrl"),im=document.getElementById("edRulePhotoPrev"),inp=document.getElementById("edRulePhotoFile");
  if(h) h.value=""; if(im){im.src="";im.style.display="none";} if(inp) inp.value="";
}
setInterval(()=>{
  try{
    if(typeof currentScreen==="undefined"||currentScreen!=="home"||!currentUser) return;
    if(document.querySelector(".modal.show")) return;
    if(Date.now()-(window._lastHoRemindAt||0)<30*60*1000) return;
    const rel=(DB.handover||[]).filter(h=>isHandoverRelevantForCurrentUser(h,true));
    if(rel.length) openHandoverQuickPopup(true);
  }catch(e){}
},30000);
'''
i=s.rfind("</script>")
s=s[:i]+extra_js+"\n"+s[i:]
open(p,"w",encoding="utf-8").write(s)
print("210c ok")

import os,re,sys
R=sys.argv[1] if len(sys.argv)>1 else "."
rp=lambda t,o,n:t.replace(o,n,1) if o in t else (_ for _ in ()).throw(RuntimeError("MISS:"+o[:45]))
gp=os.path.join(R,"app/build.gradle")
g=open(gp,encoding="utf-8").read()
g=re.sub(r'versionCode\s+\d+','versionCode 24',g,count=1)
g=re.sub(r'versionName\s+"[^"]+"','versionName "2.1.0"',g,count=1)
open(gp,"w",encoding="utf-8").write(g)
p=os.path.join(R,"app/src/main/assets/www/index.html")
s=open(p,encoding="utf-8").read()
sup_old='''  <div class="card">
    <h3 style="margin-top:0;">소모품 부족 원터치 신고</h3>
    <div class="row" style="flex-wrap:wrap;">
      <button class="btn btn-outline" style="flex:1 1 30%;" onclick="reportConsumable('비닐봉투')">🛍️ 비닐봉투</button>
      <button class="btn btn-outline" style="flex:1 1 30%;" onclick="reportConsumable('영수증 용지')">🧾 영수증 용지</button>
      <button class="btn btn-outline" style="flex:1 1 30%;" onclick="reportConsumable('빨대/젓가락')">🥢 빨대/젓가락</button>
      <button class="btn btn-outline" style="flex:1 1 30%;" onclick="reportConsumable('커피 원두/컵')">☕ 커피 원두/컵</button>
      <button class="btn btn-outline" style="flex:1 1 30%;" onclick="reportConsumable('치킨/튀김 포장지')">🍗 튀김 포장지</button>
    </div>
  </div>'''
sup_new='''  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
      <h3 style="margin:0;">소모품 부족 원터치 신고</h3>
      <button id="editSuppliesBtn" type="button" class="btn-xs" style="display:none;" onclick="openQuickSuppliesEditor()">✏️ 항목 수정</button>
    </div>
    <div id="quickSuppliesGrid" class="row" style="flex-wrap:wrap;"></div>
  </div>'''
s=rp(s,sup_old,sup_new)
s=rp(s,'<select id="handoverTargetWorker" class="input" style="margin-bottom:0;"></select>','<select id="handoverTargetWorker" class="input" style="margin-bottom:0;" onchange="onHandoverTargetChange()"></select>')
s=rp(s,'<div style="margin-bottom:8px;"><label>요일별 정리 태그','<div id="handoverMultiBox" style="display:none;margin-bottom:8px;padding:8px 10px;border:1px solid #CBD5E1;border-radius:10px;background:#F8FAFC;"></div>\n    <div style="margin-bottom:8px;"><label>요일별 정리 태그')
ho_photo_html='''    <div style="display:flex;align-items:center;gap:8px;margin:8px 0;">
      <input type="file" id="handoverPhotoInput" accept="image/*" style="display:none;" onchange="onHandoverPhotoPick(event)" />
      <button type="button" class="btn btn-outline" style="padding:7px 12px;font-size:13px;" onclick="document.getElementById('handoverPhotoInput').click()">📸 사진 첨부 (선택)</button>
      <span id="handoverPhotoPreviewWrap" style="display:none;align-items:center;gap:6px;">
        <img id="handoverPhotoPreview" style="width:42px;height:42px;object-fit:cover;border-radius:6px;border:1px solid #CBD5E1;" />
        <button type="button" class="btn-xs" style="color:#DC2626;" onclick="clearHandoverPhoto()">삭제</button>
      </span>
    </div>
    <button class="btn" style="width:100%;" onclick="addHandover()">인수인계 등록</button>'''
s=rp(s,'    <button class="btn" style="width:100%;" onclick="addHandover()">인수인계 등록</button>',ho_photo_html)
s=rp(s,'  bodyEl.textContent = item.content;\n  bodyEl.style.fontSize = readerFontSize + "px";','  bodyEl.style.whiteSpace = "pre-wrap";\n  bodyEl.textContent = item.content;\n  bodyEl.style.fontSize = readerFontSize + "px";\n  let imgBox = document.getElementById("readerPhotoBox");\n  if (!imgBox) { imgBox = document.createElement("div"); imgBox.id = "readerPhotoBox"; imgBox.style.marginTop = "12px"; bodyEl.parentNode.insertBefore(imgBox, bodyEl.nextSibling); }\n  imgBox.innerHTML = item.photoUrl ? `<img src="${esc(item.photoUrl)}" style="max-width:100%;max-height:320px;border-radius:10px;border:1px solid #CBD5E1;cursor:pointer;" onclick="openPhotoViewer(\'${esc(item.photoUrl)}\',\'${esc(item.title)}\')" />` : "";')
s=rp(s,'document.getElementById("readerPager").textContent = "0 / 0";','document.getElementById("readerPager").textContent = "0 / 0";\n    const pb0 = document.getElementById("readerPhotoBox"); if (pb0) pb0.innerHTML = "";')
open(p,"w",encoding="utf-8").write(s)
print("210a ok")

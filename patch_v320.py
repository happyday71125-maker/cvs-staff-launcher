import os, sys, re, zlib, base64
root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 39", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.2.0"', g)
open(gp, "w", encoding="utf-8").write(g)
h = open(hp, encoding="utf-8").read()

# Replace inline single-photo <img> snippets in renderHandover & openHandoverQuickPopup with renderHandoverPhotosHtml()
old_list_img = """${h.photoUrl?`<div style="margin-top:6px;"><img src="${esc(h.photoUrl)}" style="max-width:100%;max-height:200px;border-radius:8px;border:1px solid #CBD5E1;cursor:pointer;" onclick="openPhotoViewer('${esc(h.photoUrl)}','인수인계 사진')" /></div>`:""}"""
old_q1 = """${h.photoUrl?`<div style="margin-top:5px;"><img src="${esc(h.photoUrl)}" style="max-width:100%;max-height:160px;border-radius:8px;cursor:pointer;" onclick="openPhotoViewer('${esc(h.photoUrl)}','인수인계 사진')" /></div>`:""}"""
old_q2 = """${h.photoUrl?`<div style="margin-top:4px;"><img src="${esc(h.photoUrl)}" style="max-width:100%;max-height:130px;border-radius:6px;cursor:pointer;" onclick="openPhotoViewer('${esc(h.photoUrl)}','인수인계 사진')" /></div>`:""}"""

h = h.replace(old_list_img, '${typeof renderHandoverPhotosHtml==="function"?renderHandoverPhotosHtml(h.photoUrl,false):""}')
h = h.replace(old_q1, '${typeof renderHandoverPhotosHtml==="function"?renderHandoverPhotosHtml(h.photoUrl,true):""}')
h = h.replace(old_q2, '${typeof renderHandoverPhotosHtml==="function"?renderHandoverPhotosHtml(h.photoUrl,true):""}')

B64 = (
  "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"
  "/5huYd+/AYeI3gU="
)
SNIP = zlib.decompress(base64.b64decode(B64)).decode("utf-8")
if 'id="v320-script"' not in h:
    h = h.replace("</body>", SNIP + "\n</body>", 1)
open(hp, "w", encoding="utf-8").write(h)
print("v3.2.0 patch applied successfully.")

import os, sys, re, zlib, base64
root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 44", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.4.0"', g)
open(gp, "w", encoding="utf-8").write(g)
h = open(hp, encoding="utf-8").read()

old_pull = "if (Array.isArray(json.Handover) && json.Handover.length) DB.handover = json.Handover;"
new_pull = (
    "if (Array.isArray(json.Handover) && json.Handover.length) {"
    " const _hoMap = {}; (DB.handover || []).forEach(x => { if (x && x.id) _hoMap[x.id] = x; });"
    " DB.handover = json.Handover.map(r => {"
    " const prev = r && r.id ? _hoMap[r.id] : null;"
    " if (!prev) return r;"
    " return Object.assign({}, r, {"
    " targetWorker: (r.targetWorker && String(r.targetWorker).trim()) ? r.targetWorker : (prev.targetWorker || 'ALL'),"
    " targetDate: (r.targetDate && String(r.targetDate).trim()) ? r.targetDate : (prev.targetDate || ''),"
    " targetWeekday: (r.targetWeekday && String(r.targetWeekday).trim()) ? r.targetWeekday : (prev.targetWeekday || ''),"
    " photoUrl: (r.photoUrl && String(r.photoUrl).trim()) ? r.photoUrl : (prev.photoUrl || '')"
    " });"
    " });"
    " }"
)
if old_pull in h:
    h = h.replace(old_pull, new_pull, 1)

B64 = (
  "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"
)
SNIP = zlib.decompress(base64.b64decode(B64)).decode("utf-8")
if 'id="v340-script"' not in h:
    h = h.replace("</body>", SNIP + "\n</body>", 1)
open(hp, "w", encoding="utf-8").write(h)
print("v3.4.0 patch applied successfully.")

import os, sys, re, zlib, base64
root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 35", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.0.0"', g)
open(gp, "w", encoding="utf-8").write(g)
h = open(hp, encoding="utf-8").read()
h = h.replace('onclick="doClockOut()"', 'onclick="quickStaffClockOut()"')
B64 = (
  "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"
  "ujiEt0417hjXxEZ8T0eSAWKwG45zx/4fDUkjFg=="
)
SNIP = zlib.decompress(base64.b64decode(B64)).decode("utf-8")
if 'id="v300-script"' not in h:
    h = h.replace("</body>", SNIP + "\n</body>", 1)
open(hp, "w", encoding="utf-8").write(h)
print("v3.0.0 patch applied successfully.")

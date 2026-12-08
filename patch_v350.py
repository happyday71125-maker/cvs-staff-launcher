import os, sys, re, zlib, base64
root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 46", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.5.0"', g)
open(gp, "w", encoding="utf-8").write(g)
h = open(hp, encoding="utf-8").read()
B64 = (
  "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"
)
SNIP = zlib.decompress(base64.b64decode(B64)).decode("utf-8")
if 'id="v350-script"' not in h:
    h = h.replace("</body>", SNIP + "\n</body>", 1)
open(hp, "w", encoding="utf-8").write(h)
print("v3.5.0 patch applied successfully.")

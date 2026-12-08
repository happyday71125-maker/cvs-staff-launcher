import os, sys, re, zlib, base64
root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 48", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.7.0"', g)
open(gp, "w", encoding="utf-8").write(g)
h = open(hp, encoding="utf-8").read()
B64 = (
  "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"
)
SNIP = zlib.decompress(base64.b64decode(B64)).decode("utf-8")
if 'id="v370-script"' not in h:
    h = h.replace("</body>", SNIP + "\n</body>", 1)
open(hp, "w", encoding="utf-8").write(h)
print("v3.7.0 patch applied successfully.")

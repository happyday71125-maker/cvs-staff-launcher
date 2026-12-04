import os, sys, re, zlib, base64
root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 36", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.1.0"', g)
open(gp, "w", encoding="utf-8").write(g)
h = open(hp, encoding="utf-8").read()
B64 = (
  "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"
)
SNIP = zlib.decompress(base64.b64decode(B64)).decode("utf-8")
if 'id="v310-script"' not in h:
    h = h.replace("</body>", SNIP + "\n</body>", 1)
open(hp, "w", encoding="utf-8").write(h)
print("v3.1.0 patch applied successfully.")

import os, sys, re, zlib, base64
root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 41", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.3.0"', g)
open(gp, "w", encoding="utf-8").write(g)
h = open(hp, encoding="utf-8").read()
B64 = (
  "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"
)
SNIP = zlib.decompress(base64.b64decode(B64)).decode("utf-8")
if 'id="v330-script"' not in h:
    h = h.replace("</body>", SNIP + "\n</body>", 1)
open(hp, "w", encoding="utf-8").write(h)
print("v3.3.0 patch applied successfully.")

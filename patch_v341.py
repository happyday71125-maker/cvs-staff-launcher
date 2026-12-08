import os, sys, re, zlib, base64
root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
hp = os.path.join(root, "app", "src", "main", "assets", "www", "index.html")
ma_p = os.path.join(root, "app", "src", "main", "java", "com", "cvs", "stafflauncher", "MainActivity.kt")

g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 45", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.4.1"', g)
open(gp, "w", encoding="utf-8").write(g)

m = open(ma_p, encoding="utf-8").read()
old_gal = 'val galleryIntent = Intent(Intent.ACTION_GET_CONTENT).apply {\n            addCategory(Intent.CATEGORY_OPENABLE)\n            type = "image/*"\n            if (allowMultiple) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)\n        }'
new_gal = 'val galleryIntent = if (allowMultiple && Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {\n            Intent(MediaStore.ACTION_PICK_IMAGES).apply {\n                type = "image/*"\n                putExtra(MediaStore.EXTRA_PICK_IMAGES_MAX, 5)\n                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)\n            }\n        } else {\n            Intent(Intent.ACTION_GET_CONTENT).apply {\n                addCategory(Intent.CATEGORY_OPENABLE)\n                type = "image/*"\n                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)\n                if (allowMultiple) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)\n            }\n        }'
assert old_gal in m, "old_gal not found in MainActivity.kt"
m = m.replace(old_gal, new_gal, 1)
open(ma_p, "w", encoding="utf-8").write(m)

h = open(hp, encoding="utf-8").read()
B64 = (
  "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"
  "0KD821iT/x1r88h/ATB8BXE="
)
SNIP = zlib.decompress(base64.b64decode(B64)).decode("utf-8")
if 'id="v341-script"' not in h:
    h = h.replace("</body>", SNIP + "\n</body>", 1)
open(hp, "w", encoding="utf-8").write(h)
print("v3.4.1 patch applied successfully.")

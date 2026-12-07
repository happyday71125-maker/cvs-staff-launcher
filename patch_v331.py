import os, sys, re

root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
ma_p = os.path.join(root, "app", "src", "main", "java", "com", "cvs", "stafflauncher", "MainActivity.kt")

g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 42", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.3.1"', g)
open(gp, "w", encoding="utf-8").write(g)

m = open(ma_p, encoding="utf-8").read()

old_res = "val dataUri = result.data?.data\n            if (dataUri != null) {\n                results = arrayOf(dataUri)"
new_res = "val clipData = result.data?.clipData\n            val dataUri = result.data?.data\n            if (clipData != null && clipData.itemCount > 0) {\n                val list = mutableListOf<Uri>()\n                for (i in 0 until clipData.itemCount) { clipData.getItemAt(i)?.uri?.let { list.add(it) } }\n                if (list.isNotEmpty()) results = list.toTypedArray()\n            } else if (dataUri != null) {\n                results = arrayOf(dataUri)"
assert old_res in m, "old_res not found"
m = m.replace(old_res, new_res, 1)

m = m.replace(
    "val chooserIntent = createCameraAndGalleryChooser()",
    "val allowMultiple = (fileChooserParams?.mode == FileChooserParams.MODE_OPEN_MULTIPLE)\n                    val chooserIntent = createCameraAndGalleryChooser(allowMultiple)",
    1,
)
m = m.replace(
    "private fun createCameraAndGalleryChooser(): Intent {",
    "private fun createCameraAndGalleryChooser(allowMultiple: Boolean = false): Intent {",
    1,
)
m = m.replace(
    'type = "image/*"',
    'type = "image/*"\n            if (allowMultiple) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)',
    1,
)

open(ma_p, "w", encoding="utf-8").write(m)
print("v3.3.1 patch applied successfully.")

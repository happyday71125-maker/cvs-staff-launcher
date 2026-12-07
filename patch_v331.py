import os, sys, re

root = sys.argv[1] if len(sys.argv) > 1 else "."
gp = os.path.join(root, "app", "build.gradle")
ma_p = os.path.join(root, "app", "src", "main", "java", "com", "cvs", "stafflauncher", "MainActivity.kt")

# 1. Bump versionCode 42 / versionName "3.3.1"
g = open(gp, encoding="utf-8").read()
g = re.sub(r"versionCode\s+\d+", "versionCode 42", g)
g = re.sub(r'versionName\s+"[^"]+"', 'versionName "3.3.1"', g)
open(gp, "w", encoding="utf-8").write(g)

# 2. Patch MainActivity.kt to support multi-photo gallery selection (clipData + EXTRA_ALLOW_MULTIPLE)
m = open(ma_p, encoding="utf-8").read()

old_res = """        if (result.resultCode == Activity.RESULT_OK) {
            val dataUri = result.data?.data
            if (dataUri != null) {
                results = arrayOf(dataUri)
            } else if (cameraPhotoUri != null) {
                results = arrayOf(cameraPhotoUri!!)
            }
        }"""

new_res = """        if (result.resultCode == Activity.RESULT_OK) {
            val clipData = result.data?.clipData
            val dataUri = result.data?.data
            if (clipData != null && clipData.itemCount > 0) {
                val list = mutableListOf<Uri>()
                for (i in 0 until clipData.itemCount) {
                    clipData.getItemAt(i)?.uri?.let { list.add(it) }
                }
                if (list.isNotEmpty()) results = list.toTypedArray()
            } else if (dataUri != null) {
                results = arrayOf(dataUri)
            } else if (cameraPhotoUri != null) {
                results = arrayOf(cameraPhotoUri!!)
            }
        }""

assert old_res in m, "fileChooserLauncher block not found"
m = m.replace(old_res, new_res, 1)

old_call = "val chooserIntent = createCameraAndGalleryChooser()"
new_call = "val allowMultiple = (fileChooserParams?.mode == FileChooserParams.MODE_OPEN_MULTIPLE)\n                    val chooserIntent = createCameraAndGalleryChooser(allowMultiple)"
assert old_call in m, "createCameraAndGalleryChooser call not found"
m = m.replace(old_call, new_call, 1)

old_sig = "private fun createCameraAndGalleryChooser(): Intent {"
new_sig = "private fun createCameraAndGalleryChooser(allowMultiple: Boolean = false): Intent {"
assert old_sig in m, "createCameraAndGalleryChooser signature not found"
m = m.replace(old_sig, new_sig, 1)

old_gal = """        val galleryIntent = Intent(Intent.ACTION_GET_CONTENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "image/*"
        }""
new_gal = """        val galleryIntent = Intent(Intent.ACTION_GET_CONTENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "image/*"
            if (allowMultiple) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)
        }"""
assert old_gal in m, "galleryIntent block not found"
m = m.replace(old_gal, new_gal, 1)

open(ma_p, "w", encoding="utf-8").write(m)
print("v3.3.1 patch applied successfully.")

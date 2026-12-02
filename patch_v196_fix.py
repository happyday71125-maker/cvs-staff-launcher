import os,re,sys
mode=sys.argv[1] if len(sys.argv)>1 else "post"
R=sys.argv[2] if len(sys.argv)>2 else "."
rw=lambda rel,fn:(lambda p,t:open(p,"w",encoding="utf-8").write(fn(t)))(os.path.join(R,rel),open(os.path.join(R,rel),encoding="utf-8").read())
pre=lambda:(
rw("patch_v192.py",lambda s:s.replace(r"r'function exportRecordsCsv\(\)\s*\{.*?\n\}'",r"r'function exportRecordsCsv\(\)[^\n]+'").replace(r"r'async function pollChatFromGoogle\(silent\)\s*\{.*?\n\}'",r"r'async function pollChatFromGoogle\(silent\)[^\n]+'")),
rw("patch_v194c.py",lambda s:s.replace("s=sp(s,'function renderShi',');\\n}',n)","s=sp(s,'function renderShi','\\n',n+'\\n')")),
print("v196 pre-fix ok")
)
post=lambda:(
rw("app/build.gradle",lambda g:re.sub(r'versionName\s+"[^"]+"','versionName "1.9.6"',re.sub(r"versionCode\s+\d+","versionCode 19",g))),
rw("app/src/main/AndroidManifest.xml",lambda m:m.replace('android:allowBackup="true"','android:allowBackup="false"')),
rw("app/src/main/java/com/cvs/stafflauncher/MainActivity.kt",lambda k:k.replace('"1.9.5 (Build 18)"','"1.9.6 (Build 19)"')),
rw("app/src/main/assets/www/index.html",lambda h:h.replace("Web Preview 1.9.5","Web Preview 1.9.6")),
print("v196 post-fix ok")
)
pre() if mode=="pre" else post()

import json, os, subprocess, urllib.request

out = {}
def sh(c, t=300):
    try:
        r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()[:1200]
    except Exception as e:
        return "EXC " + str(e)[:100]

# ---- 1) 中文语言包 ----
out["pip"] = sh("python -m pip install -q jupyterlab-language-pack-zh-CN 2>&1 | tail -4; python -m pip show jupyterlab-language-pack-zh-CN 2>/dev/null | head -2")

# ---- 2) 写 locale 设置 ----
d = "/root/.jupyter/lab/user-settings/@jupyterlab/translation-extension"
os.makedirs(d, exist_ok=True)
p = os.path.join(d, "plugin.jupyterlab-settings")
open(p, "w").write('{\n    "locale": "zh_CN"\n}\n')
out["settings"] = open(p).read()

# 顺便写到 lab 配置目录（有些版本读这里）
d2 = "/root/.jupyter/labconfig"
os.makedirs(d2, exist_ok=True)
open(os.path.join(d2, "default_setting_overrides.json"), "w").write('{\n  "@jupyterlab/translation-extension:plugin": {\n    "locale": "zh_CN"\n  }\n}\n')

out["installed_packs"] = sh("python -m pip list 2>/dev/null | grep -i language")

# ---- 3) ComfyUI 在哪 ----
out["proc"] = sh("ps aux | grep -E '[m]ain.py' | head -4")
out["find"] = sh("find / -maxdepth 5 -name main.py -path '*omfy*' 2>/dev/null | head -6")
out["ws"] = sh("ls /workspace | head -12")
for port in [8188, 8189, 7860]:
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/system_stats" % port, timeout=3) as r:
            j = json.loads(r.read().decode())
        out["comfy_%d" % port] = {
            "ver": (j.get("system") or {}).get("comfyui_version"),
            "torch": (j.get("system") or {}).get("pytorch_version"),
            "argv": (j.get("system") or {}).get("argv"),
        }
    except Exception as e:
        out["comfy_%d" % port] = type(e).__name__

print(json.dumps(out, ensure_ascii=False, indent=1))

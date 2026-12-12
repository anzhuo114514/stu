import json, os, subprocess, glob, urllib.request

out = {}
def sh(c, t=60):
    try:
        r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()[:1200]
    except Exception as e:
        return "EXC " + str(e)[:100]

# ComfyUI 在哪
out["proc"] = sh("ps aux | grep -E '[m]ain.py|[c]omfy' | head -5")
out["find_main"] = sh("find / -maxdepth 5 -name main.py -path '*omfy*' 2>/dev/null | head -8")
out["workspace"] = sh("ls -la /workspace | head -20")
out["ports"] = sh("ss -ltn 2>/dev/null | head -12")

# 8188 任何变体
for p in [8188, 8189, 8888, 7860]:
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/system_stats" % p, timeout=3) as r:
            j = json.loads(r.read().decode())
        out["comfy_%d" % p] = {
            "ver": (j.get("system") or {}).get("comfyui_version"),
            "torch": (j.get("system") or {}).get("pytorch_version"),
            "args": (j.get("system") or {}).get("argv"),
            "devices": [d.get("name") for d in j.get("devices", [])],
        }
    except Exception as e:
        out["comfy_%d" % p] = str(e)[:40]

# 已装模型（猜几个常见根）
roots = ["/workspace/ComfyUI", "/workspace/comfyui", "/root/ComfyUI", "/opt/ComfyUI", "/comfyui"]
for r in roots:
    if os.path.isdir(r):
        out["root_" + r] = sh("ls -la %s | head -8" % r)

print(json.dumps(out, ensure_ascii=False, indent=1))

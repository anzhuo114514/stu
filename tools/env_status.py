import json, os, subprocess, urllib.request

out = {}
def sh(c, t=30):
    try:
        r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()[:900]
    except Exception as e:
        return "EXC " + str(e)[:100]

try:
    with urllib.request.urlopen("http://127.0.0.1:8188/system_stats", timeout=4) as r:
        st = json.loads(r.read().decode())
    out["comfy"] = "up " + str((st.get("system") or {}).get("comfyui_version")) + " torch=" + str((st.get("system") or {}).get("pytorch_version"))
except Exception as e:
    out["comfy"] = "down: " + str(e)[:60]

out["proc"] = sh("pgrep -af 'main.py' | head -3")
out["root"] = sh("ls /workspace/ComfyUI 2>&1 | head -6")
out["comfy_log"] = sh("tail -6 /workspace/inference/comfyui.log 2>&1")
for d in ["checkpoints", "loras", "vae", "text_encoders", "diffusion_models"]:
    out["m_" + d] = sh("ls -l /workspace/ComfyUI/models/%s 2>/dev/null | tail -5" % d)
out["disk"] = sh("df -h /workspace | tail -1")
print(json.dumps(out, ensure_ascii=False, indent=1))

import json, os, subprocess
def sh(c, t=30):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
    return ((r.stdout or "") + (r.stderr or "")).strip()[:1200]
out = {}
out["log_tail"] = sh("tail -12 /workload/bootstrap.log 2>&1")
M = "/workload/ComfyUI/models"
r = {}
for d in ["checkpoints", "loras", "vae", "upscale_models"]:
    p = os.path.join(M, d)
    if os.path.isdir(p):
        for f in sorted(os.listdir(p)):
            if f.endswith((".safetensors", ".pth")):
                r[d + "/" + f] = round(os.path.getsize(os.path.join(p, f)) / 1e9, 2)
out["files"] = r
out["curl"] = sh("pgrep -c curl 2>/dev/null || echo 0")
print(json.dumps(out, ensure_ascii=False, indent=1))

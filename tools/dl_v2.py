import json, os, subprocess, urllib.request

M = "/workload/ComfyUI/models"
for d in ["vae", "upscale_models", "checkpoints", "controlnet"]:
    os.makedirs(os.path.join(M, d), exist_ok=True)

JOBS = [
    ("https://huggingface.co/stabilityai/sdxl-vae/resolve/main/sdxl_vae.safetensors",
     M + "/vae/sdxl_vae.safetensors", 330_000_000),
    ("https://huggingface.co/lokCX/4x-Ultrasharp/resolve/main/4x-UltraSharp.pth",
     M + "/upscale_models/4x-UltraSharp.pth", 60_000_000),
    ("https://huggingface.co/Kim2091/AnimeSharp/resolve/main/4x-AnimeSharp.pth",
     M + "/upscale_models/4x-AnimeSharp.pth", 60_000_000),
    ("https://huggingface.co/Laxhar/noobai-XL-1.1/resolve/main/NoobAI-XL-v1.1.safetensors",
     M + "/checkpoints/noobai-xl-v1.1.safetensors", 7_000_000_000),
]

def head(url):
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=20) as r:
            return {"code": r.status, "len": int(r.headers.get("content-length") or 0)}
    except Exception as e:
        return {"err": str(e)[:80]}

res = []
for url, dest, exp in JOBS:
    if os.path.exists(dest) and os.path.getsize(dest) >= exp * 0.98:
        res.append([os.path.basename(dest), "skip"])
        continue
    h = head(url)
    if "err" in h:
        res.append([os.path.basename(dest), "HEAD FAIL " + h["err"]])
        continue
    lf = open(dest + ".log", "w")
    p = subprocess.Popen(["curl", "-sL", "-C", "-", "--retry", "4", "--retry-delay", "3", "-o", dest, url],
                         stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
    res.append([os.path.basename(dest), "pid %d" % p.pid, h.get("len")])

print(json.dumps({"jobs": res}, ensure_ascii=False, indent=1))

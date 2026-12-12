import json
import os
import subprocess
import time
import urllib.request

ROOT = "/workspace/ComfyUI"
CKPT = ROOT + "/models/checkpoints"
LORA = ROOT + "/models/loras"
OUT = "/workspace/inference/outputs"
LOG = "/workspace/inference/comfyui.log"

for d in (OUT, LORA):
    os.makedirs(d, exist_ok=True)

jobs = [
    ("https://huggingface.co/duongve/Loras_Diffusion_model/resolve/main/Illustrious_XL/illu_Nagasaki_Soyo-64.safetensors",
     LORA + "/soyo_illu_duongve.safetensors", 100_000_000),
    ("https://huggingface.co/shirakanba/lora2/resolve/main/Illustrious/oji3.safetensors",
     LORA + "/ojisan_v3exp.safetensors", 800_000_000),
]

procs = []
for url, dest, minb in jobs:
    if os.path.exists(dest) and os.path.getsize(dest) >= minb:
        continue
    lf = open(dest + ".log", "w")
    procs.append((subprocess.Popen(["curl", "-sL", "--retry", "2", "-o", dest, url],
                                   stdout=lf, stderr=subprocess.STDOUT), dest))
for p, dest in procs:
    try:
        p.wait(timeout=600)
    except Exception:
        p.kill()


def up():
    try:
        with urllib.request.urlopen("http://127.0.0.1:8188/system_stats", timeout=4) as r:
            return json.loads(r.read())
    except Exception:
        return None


if not up():
    log = open(LOG, "a")
    subprocess.Popen(
        ["python", "main.py", "--listen", "--port", "8188", "--output-directory", OUT],
        cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)

st = None
for _ in range(120):
    st = up()
    if st:
        break
    time.sleep(2)

tail = ""
try:
    lines = open(LOG, errors="ignore").read().strip().splitlines()
    tail = "\n".join(lines[-14:])
except Exception as e:
    tail = "ERR " + str(e)

files = {}
for d in (CKPT, LORA):
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith(".safetensors"):
                files[f] = round(os.path.getsize(os.path.join(d, f)) / 1e6, 1)

print(json.dumps({
    "comfy_ready": bool(st),
    "devices": [x.get("name") for x in (st or {}).get("devices", [])],
    "comfy_ver": (st or {}).get("system", {}).get("comfyui_version"),
    "torch": (st or {}).get("system", {}).get("pytorch_version"),
    "vram_gb": round(((st or {}).get("devices") or [{}])[0].get("vram_total", 0) / 1e9, 1),
    "files_mb": files,
    "log_tail": tail[-900:],
}, ensure_ascii=False, indent=1))

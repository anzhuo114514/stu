import json
import os
import subprocess
import time
import urllib.request

API = "http://127.0.0.1:8189"
OUT = "/workload/inference/outputs"
SD = "/workload/sd-scripts"
LOG = "/workload/train/logs"


def get(p, t=30):
    with urllib.request.urlopen(API + p, timeout=t) as r:
        return json.loads(r.read().decode())


def sh(c, t=90):
    try:
        r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()[:1400]
    except Exception as e:
        return "EXC " + str(e)[:120]

out = {}
out["kohaku"] = sh("stat -c%s /workload/ComfyUI/models/checkpoints/kohaku-xl-epsilon-rev2.safetensors 2>&1 | head -1")
out["train_imgs"] = sh("ls /workload/train/img/10_soyo/*.jpg 2>/dev/null | wc -l")
out["train_txts"] = sh("ls /workload/train/img/10_soyo/*.txt 2>/dev/null | wc -l")
out["sample_caption"] = sh("head -1 /workload/train/img/10_soyo/soyo_00.txt 2>/dev/null")
out["sdxl_script"] = sh("ls /workload/sd-scripts/sdxl_train_network.py 2>&1")
print(json.dumps(out, ensure_ascii=False, indent=1))

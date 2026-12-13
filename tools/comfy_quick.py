import json, os, subprocess

def sh(c, t=60):
    try:
        p = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t)
        return (p.stdout + p.stderr).strip()[:1200]
    except Exception as e:
        return "ERR " + str(e)[:250]

R = "/workload/ComfyUI"
M = R + "/models"
OUT = "/workload/inference/outputs"
CK = M + "/checkpoints"
LO = M + "/loras"
VA = M + "/vae"

for d in (CK, LO, VA, M + "/upscale_models", OUT):
    os.makedirs(d, exist_ok=True)

TOK = os.environ.get("GH_TOK", "")

out = {}

# 1) 依赖：排掉 torch 系，保留 ROCm 版
req_py = r'''
import sys
src, dst = "/workload/ComfyUI/requirements.txt", "/tmp/req_keep.txt"
keep = []
for line in open(src):
    s = line.strip(); low = s.lower()
    if not s or low.startswith(("torch", "torchvision", "torchaudio", "--extra-index-url", "-f ", "--find-links")):
        continue
    keep.append(s)
open(dst, "w").write("\n".join(keep) + "\n")
print("kept", len(keep))
'''
open("/tmp/_req.py", "w").write(req_py)
sh("cd /workload/ComfyUI && python3 /tmp/_req.py && pip install -q -r /tmp/req_keep.txt 2>&1 | tail -4", 420)
out["deps"] = sh("python3 -c 'import torch,torchvision;print(torch.__version__, torchvision.__version__)' 2>&1 | tail -1")

# 2) 三个模型并行下载
KURL = "https://huggingface.co/KBlueLeaf/Kohaku-XL-Epsilon-rev2/resolve/main/kohaku-xl-epsilon-rev2.safetensors"
VURL = "https://huggingface.co/stabilityai/sdxl-vae/resolve/main/sdxl_vae.safetensors"
LURL = "https://github.com/anzhuo114514/stu/releases/download/soyo-lora-v1/soyo_kohaku_v1-step00001600.safetensors"

sh(f"nohup curl -sL -C - --retry 6 --retry-delay 2 -o {CK}/kohaku-xl-epsilon-rev2.safetensors '{KURL}' > /workload/dl_k.log 2>&1 &")
sh(f"nohup curl -sL -C - --retry 6 --retry-delay 2 -o {VA}/sdxl_vae.safetensors '{VURL}' > /workload/dl_v.log 2>&1 &")
sh(f"nohup curl -sL -H 'Authorization: Bearer {TOK}' --retry 6 -o {LO}/soyo_kohaku_v1-step00001600.safetensors '{LURL}' > /workload/dl_l.log 2>&1 &")

import time
time.sleep(20)
out["dl_state"] = sh(f"ls -lh {CK} {VA} {LO} 2>&1 | grep -E 'safetensors|total'")
out["dl_jobs"] = sh("pgrep -af 'curl -sL' | grep -v pgrep | head -4")
print(json.dumps(out, ensure_ascii=False, indent=1))
